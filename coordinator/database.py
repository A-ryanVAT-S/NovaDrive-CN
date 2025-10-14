# coordinator/database.py
# Simple in-memory storage for all metadata

import threading
from typing import Dict, List, Optional
from datetime import datetime

_lock = threading.RLock()

# All our data lives in these three dictionaries
_nodes: Dict[str, dict] = {}   # which nodes exist and their status
_files: Dict[str, dict] = {}   # files users uploaded
_chunks: Dict[str, dict] = {}  # where each chunk is stored


# Node operations

def initialize_nodes(node_addresses: List[str]) -> None:
    with _lock:
        for address in node_addresses:
            if address not in _nodes:
                _nodes[address] = {
                    "address": address,
                    "status": "UNKNOWN",
                    "last_checked": None,
                    "failure_count": 0,
                    "total_chunks": 0,
                }


def get_all_nodes() -> Dict[str, dict]:
    with _lock:
        return dict(_nodes)


def get_online_nodes() -> List[str]:
    with _lock:
        return [addr for addr, info in _nodes.items() if info["status"] == "ONLINE"]


def get_node_status(node_address: str) -> Optional[str]:
    with _lock:
        node = _nodes.get(node_address)
        return node["status"] if node else None


def update_node_status(node_address: str, status: str, metrics: dict = None) -> None:
    with _lock:
        if node_address in _nodes:
            _nodes[node_address]["status"] = status
            _nodes[node_address]["last_checked"] = datetime.now()
            
            if status == "ONLINE":
                _nodes[node_address]["failure_count"] = 0
                if metrics:
                    _nodes[node_address]["metrics"] = metrics
            else:
                _nodes[node_address]["failure_count"] += 1


def increment_node_chunk_count(node_address: str) -> None:
    with _lock:
        if node_address in _nodes:
            _nodes[node_address]["total_chunks"] = _nodes[node_address].get("total_chunks", 0) + 1


# File operations

def create_file_record(file_id: str, filename: str, num_chunks: int, user_id: str) -> dict:
    with _lock:
        file_record = {
            "file_id": file_id,
            "filename": filename,
            "num_chunks": num_chunks,
            "user_id": user_id,
            "upload_time": datetime.now().isoformat(),
            "status": "UPLOADING",
            "chunk_ids": []
        }
        _files[file_id] = file_record
        return file_record


def get_file(file_id: str) -> Optional[dict]:
    with _lock:
        return _files.get(file_id)


def get_all_files(user_id: str = None) -> List[dict]:
    with _lock:
        if user_id:
            return [f for f in _files.values() if f["user_id"] == user_id]
        return list(_files.values())


def update_file_status(file_id: str, status: str) -> None:
    with _lock:
        if file_id in _files:
            _files[file_id]["status"] = status


def add_chunk_to_file(file_id: str, chunk_id: str) -> None:
    with _lock:
        if file_id in _files:
            if chunk_id not in _files[file_id]["chunk_ids"]:
                _files[file_id]["chunk_ids"].append(chunk_id)


def delete_file(file_id: str) -> bool:
    with _lock:
        if file_id not in _files:
            return False
        
        chunk_ids = _files[file_id].get("chunk_ids", [])
        
        for chunk_id in chunk_ids:
            if chunk_id in _chunks:
                del _chunks[chunk_id]
        
        del _files[file_id]
        return True


# Chunk operations

def create_chunk_record(chunk_id: str, file_id: str, chunk_index: int, replica_locations: List[str]) -> dict:
    with _lock:
        chunk_record = {
            "chunk_id": chunk_id,
            "file_id": file_id,
            "chunk_index": chunk_index,
            "replica_locations": replica_locations,
            "created_at": datetime.now().isoformat()
        }
        _chunks[chunk_id] = chunk_record
        
        for node_addr in replica_locations:
            increment_node_chunk_count(node_addr)
        
        return chunk_record


def get_chunk(chunk_id: str) -> Optional[dict]:
    with _lock:
        return _chunks.get(chunk_id)


def get_all_chunks() -> Dict[str, dict]:
    with _lock:
        return dict(_chunks)


def get_chunks_for_file(file_id: str) -> List[dict]:
    with _lock:
        file_chunks = [c for c in _chunks.values() if c["file_id"] == file_id]
        return sorted(file_chunks, key=lambda x: x["chunk_index"])


def update_chunk_replicas(chunk_id: str, replica_locations: List[str]) -> None:
    with _lock:
        if chunk_id in _chunks:
            _chunks[chunk_id]["replica_locations"] = replica_locations


def add_chunk_replica(chunk_id: str, node_address: str) -> bool:
    with _lock:
        if chunk_id in _chunks:
            if node_address not in _chunks[chunk_id]["replica_locations"]:
                _chunks[chunk_id]["replica_locations"].append(node_address)
                increment_node_chunk_count(node_address)
                return True
        return False


def remove_chunk_replica(chunk_id: str, node_address: str) -> bool:
    with _lock:
        if chunk_id in _chunks:
            if node_address in _chunks[chunk_id]["replica_locations"]:
                _chunks[chunk_id]["replica_locations"].remove(node_address)
                return True
        return False


def get_under_replicated_chunks(required_replicas: int) -> List[dict]:
    # Find chunks that don't have enough copies on healthy nodes
    with _lock:
        online_nodes = get_online_nodes()
        under_replicated = []
        
        for chunk_id, chunk_info in _chunks.items():
            online_replicas = [
                loc for loc in chunk_info["replica_locations"]
                if loc in online_nodes
            ]
            
            if len(online_replicas) < required_replicas:
                under_replicated.append({
                    **chunk_info,
                    "online_replica_count": len(online_replicas),
                    "online_replicas": online_replicas
                })
        
        return under_replicated


def get_system_stats() -> dict:
    with _lock:
        online_nodes = [n for n in _nodes.values() if n["status"] == "ONLINE"]
        offline_nodes = [n for n in _nodes.values() if n["status"] == "OFFLINE"]
        
        return {
            "total_nodes": len(_nodes),
            "online_nodes": len(online_nodes),
            "offline_nodes": len(offline_nodes),
            "total_files": len(_files),
            "total_chunks": len(_chunks),
            "uploaded_files": len([f for f in _files.values() if f["status"] == "UPLOADED"]),
            "uploading_files": len([f for f in _files.values() if f["status"] == "UPLOADING"]),
        }
