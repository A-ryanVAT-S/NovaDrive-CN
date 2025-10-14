# coordinator/node_manager.py
# Handles node selection, health checks, and self-healing

import random
import asyncio
import httpx
import logging
from typing import List, Optional

from . import database as db
from . import config

logger = logging.getLogger(__name__)


def has_available_storage(node_address: str) -> bool:
    """Check if node has space left (if limit is set)"""
    if config.MAX_STORAGE_PER_NODE_GB is None:
        return True  # no limit set
    
    nodes = db.get_all_nodes()
    node = nodes.get(node_address)
    
    if not node or "metrics" not in node:
        return True  # assume it's okay if we don't have metrics yet
    
    metrics = node["metrics"]
    used_gb = metrics.get("chunks_size_mb", 0) / 1024
    
    return used_gb < config.MAX_STORAGE_PER_NODE_GB


def select_nodes_for_replica(exclude_nodes: List[str] = None) -> List[str]:
    """Pick nodes to store a chunk"""
    online_nodes = db.get_online_nodes()
    
    if exclude_nodes:
        online_nodes = [n for n in online_nodes if n not in exclude_nodes]
    
    # Filter nodes that have storage available
    nodes_with_space = [n for n in online_nodes if has_available_storage(n)]
    
    if len(nodes_with_space) < config.REPLICATION_FACTOR:
        raise ValueError(
            f"Need {config.REPLICATION_FACTOR} nodes with available storage, "
            f"but only {len(nodes_with_space)} available"
        )
    
    selected = random.sample(nodes_with_space, config.REPLICATION_FACTOR)
    logger.info(f"Selected nodes: {selected}")
    return selected


def select_node_for_download(chunk_id: str) -> Optional[str]:
    """Pick a healthy node to download a chunk from"""
    chunk = db.get_chunk(chunk_id)
    if not chunk:
        return None
    
    online_nodes = db.get_online_nodes()
    available = [loc for loc in chunk["replica_locations"] if loc in online_nodes]
    
    if not available:
        logger.warning(f"No online nodes have chunk {chunk_id}")
        return None
    
    return random.choice(available)


async def check_node_health(node_address: str, client: httpx.AsyncClient) -> bool:
    """Check if a node is alive"""
    try:
        response = await client.get(
            f"{node_address}/health",
            timeout=config.HEALTH_CHECK_TIMEOUT
        )
        
        if response.status_code == 200:
            data = response.json()
            if data.get("status") == "ok":
                metrics = data.get("metrics", {})
                db.update_node_status(node_address, "ONLINE", metrics)
                logger.info(f"{node_address} is ONLINE")
                return True
        
        logger.warning(f"{node_address} returned bad status")
        return False
        
    except Exception as e:
        logger.warning(f"{node_address} health check failed: {str(e)}")
        return False


async def run_health_checks():
    """Background task that monitors all nodes"""
    logger.info("Health monitoring started")
    
    async with httpx.AsyncClient() as client:
        while True:
            try:
                logger.info("Checking all nodes...")
                
                nodes = db.get_all_nodes()
                tasks = [check_node_health(addr, client) for addr in nodes.keys()]
                results = await asyncio.gather(*tasks, return_exceptions=True)
                
                for node_addr, result in zip(nodes.keys(), results):
                    if isinstance(result, Exception) or not result:
                        db.update_node_status(node_addr, "OFFLINE")
                
                await trigger_self_healing()
                await asyncio.sleep(config.HEALTH_CHECK_INTERVAL)
                
            except Exception as e:
                logger.error(f"Health check error: {str(e)}")
                await asyncio.sleep(config.HEALTH_CHECK_INTERVAL)


async def replicate_chunk(source_node: str, chunk_id: str, destination_node: str) -> bool:
    """Tell a node to copy a chunk to another node"""
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{source_node}/replicate",
                json={
                    "chunk_id": chunk_id,
                    "destination_address": destination_node
                }
            )
            
            if response.status_code == 200:
                logger.info(f"Replicated {chunk_id} from {source_node} to {destination_node}")
                return True
            else:
                logger.error(f"Replication failed: HTTP {response.status_code}")
                return False
                
    except Exception as e:
        logger.error(f"Error replicating {chunk_id}: {str(e)}")
        return False


async def trigger_self_healing():
    """Fix chunks that don't have enough copies"""
    try:
        under_replicated = db.get_under_replicated_chunks(config.REPLICATION_FACTOR)
        
        if not under_replicated:
            logger.info("All chunks healthy")
            return
        
        logger.warning(f"Found {len(under_replicated)} chunks needing repair")
        
        online_nodes = db.get_online_nodes()
        
        for chunk_info in under_replicated:
            chunk_id = chunk_info["chunk_id"]
            online_replicas = chunk_info["online_replicas"]
            needed = config.REPLICATION_FACTOR - len(online_replicas)
            
            if not online_replicas:
                logger.error(f"Chunk {chunk_id} has no copies! Data lost.")
                continue
            
            source_node = online_replicas[0]
            
            # Find nodes that don't have this chunk yet
            available_dests = [
                node for node in online_nodes
                if node not in chunk_info["replica_locations"] and has_available_storage(node)
            ]
            
            if len(available_dests) < needed:
                logger.warning(f"Not enough nodes to fully replicate {chunk_id}")
                needed = len(available_dests)
            
            for i in range(needed):
                dest_node = available_dests[i]
                success = await replicate_chunk(source_node, chunk_id, dest_node)
                
                if success:
                    db.add_chunk_replica(chunk_id, dest_node)
                    logger.info(f"Healed: added {chunk_id} to {dest_node}")
        
        logger.info("Self-healing complete")
        
    except Exception as e:
        logger.error(f"Self-healing error: {str(e)}")


def get_node_statistics() -> List[dict]:
    """Get detailed info about all nodes"""
    nodes = db.get_all_nodes()
    return [
        {
            "address": addr,
            "status": info["status"],
            "last_checked": info["last_checked"].isoformat() if info["last_checked"] else None,
            "total_chunks": info.get("total_chunks", 0),
            "metrics": info.get("metrics", {})
        }
        for addr, info in nodes.items()
    ]
