# Storage Node================================================================================

                           NOVADRIVE STORAGE NODE

Worker node that stores encrypted file chunks. Simple, stateless, and fast.================================================================================



## SetupOVERVIEW

--------------------------------------------------------------------------------

```bashThe Storage Node is a worker component in the NovaDrive distributed file 

pip install -r requirements.txtstorage system. Each node runs independently on a separate machine and stores 

```encrypted data chunks in its local filesystem.



## RunStorage Nodes are simple by design: they store, retrieve, and delete chunks 

on command. They know nothing about files, users, or the system's metadata.

```bashAll intelligence resides in the Coordinator.

python main.py --node-id node1 --port 8001

```================================================================================

FEATURES

Or use environment variables:================================================================================

```bash

export NODE_ID=node11. Chunk Storage

export PORT=8001   - Store encrypted binary chunks (PUT /chunks/{chunk_id})

python main.py   - Retrieve chunks (GET /chunks/{chunk_id})

```   - Delete chunks (DELETE /chunks/{chunk_id})



## Multiple Nodes2. Health Monitoring

   - Report operational status (GET /health)

Run 3 instances (on different machines or same machine):   - Provide storage metrics: disk space, chunk count, utilization

   - Coordinator uses this for node selection and failure detection

```bash

# Terminal 13. Self-Healing via Replication

python main.py --node-id node1 --port 8001   - Replicate chunks to other nodes (POST /replicate)

   - Maintains data redundancy when nodes fail

# Terminal 2   - Replication factor: 2 (each chunk stored on 2 nodes)

python main.py --node-id node2 --port 8001

4. Storage Limit Configuration

# Terminal 3   - Set maximum storage per node (default: unlimited)

python main.py --node-id node3 --port 8001   - Node rejects new chunks when limit reached

```   - Helps balance storage across network



## What It Does================================================================================

API ENDPOINTS

- Stores chunks as files in `/chunks` folder================================================================================

- Accepts chunk uploads via PUT

- Serves chunk downloads via GETPUT /chunks/{chunk_id}

- Deletes chunks via DELETE    Store encrypted chunk data

- Replicates chunks to other nodes    Body: Binary data (application/octet-stream)

- Reports health status    Returns: {status, chunk_id, size_bytes}

- Tracks storage usage

GET /chunks/{chunk_id}

## Endpoints    Retrieve chunk by ID

    Returns: Binary data stream

- `PUT /chunks/{chunk_id}` - Store chunk

- `GET /chunks/{chunk_id}` - Download chunkDELETE /chunks/{chunk_id}

- `DELETE /chunks/{chunk_id}` - Delete chunk    Delete chunk from storage

- `POST /replicate` - Copy chunk from another node    Returns: {status, chunk_id}

- `GET /health` - Node status and metrics

GET /health

No database needed. All chunks stored as files.    Node health check with metrics

    Returns: {status: "ok", metrics: {...}}

POST /replicate
    Copy chunk to another node
    Body: {chunk_id, destination_address}
    Returns: {status, chunk_id, destination}

GET /
    Node information
    Returns: {service, version, status, chunk_count}

================================================================================
DEPLOYMENT
================================================================================

PREREQUISITES
--------------------------------------------------------------------------------
- Python 3.8+
- Same local network for all nodes
- Firewall allowing port 8001

INSTALLATION
--------------------------------------------------------------------------------
1. Copy storage_node folder to each machine

2. Install dependencies:
   cd storage_node
   pip install -r requirements.txt

3. Find local IP address:
   Windows: ipconfig
   Linux:   ifconfig

4. Start the server:
   uvicorn main:app --host 0.0.0.0 --port 8001

EXAMPLE: 3-NODE NETWORK
--------------------------------------------------------------------------------
| Node | Machine | IP Address      | Port | URL                        |
|------|---------|-----------------|------|----------------------------|
| 1    | PC-A    | 192.168.1.102   | 8001 | http://192.168.1.102:8001 |
| 2    | PC-B    | 192.168.1.103   | 8001 | http://192.168.1.103:8001 |
| 3    | PC-C    | 192.168.1.104   | 8001 | http://192.168.1.104:8001 |

All machines must be on the same subnet (e.g., 192.168.1.x)

FIREWALL CONFIGURATION
--------------------------------------------------------------------------------
Windows:
    New-NetFirewallRule -DisplayName "NovaDrive Node" -Direction Inbound -Protocol TCP -LocalPort 8001 -Action Allow

Linux (ufw):
    sudo ufw allow 8001/tcp

STORAGE LIMIT CONFIGURATION (OPTIONAL)
--------------------------------------------------------------------------------
To limit storage per node, edit main.py and set:
    MAX_STORAGE_GB = 50  # Allow only 50GB per node

This prevents a single node from consuming all available disk space.

================================================================================
SYSTEM ARCHITECTURE
================================================================================

                        ┌─────────────────────┐
                        │    COORDINATOR      │
                        │  (Metadata Brain)   │
                        │   - File registry   │
                        │   - Chunk mapping   │
                        │   - Health checks   │
                        │   - Self-healing    │
                        └──────────┬──────────┘
                                   │
            ┌──────────────────────┼──────────────────────┐
            │                      │                      │
            ▼                      ▼                      ▼
    ┌───────────────┐      ┌───────────────┐     ┌───────────────┐
    │   NODE 1      │      │   NODE 2      │     │   NODE 3      │
    │ 192.168.1.102 │      │ 192.168.1.103 │     │ 192.168.1.104 │
    ├───────────────┤      ├───────────────┤     ├───────────────┤
    │   chunks/     │      │   chunks/     │     │   chunks/     │
    │   ├─ abc123   │      │   ├─ abc123   │     │   ├─ def456   │
    │   └─ def456   │      │   └─ ghi789   │     │   └─ ghi789   │
    └───────────────┘      └───────────────┘     └───────────────┘
    
    Each chunk replicated on 2 nodes for redundancy
    Example: Chunk abc123 stored on Node 1 and Node 2

WHY REPLICATION FACTOR = 2?
--------------------------------------------------------------------------------
- Balance between redundancy and storage efficiency
- System survives 1 node failure
- Uses 2x storage (better than 3x)
- Example: 100GB file needs 200GB total across all nodes

INDEPENDENCE OF NODES
--------------------------------------------------------------------------------
Each Storage Node is completely independent:
- Separate process (own Python/FastAPI instance)
- Separate storage (own chunks/ directory on local disk)
- Separate metrics (own disk usage, chunk count)
- Unique network address (own IP:port)
- No inter-node communication (except replication commands)

FAULT TOLERANCE
--------------------------------------------------------------------------------
When a node fails:
1. Coordinator detects failure via health check timeout
2. Coordinator marks node as OFFLINE
3. Coordinator finds chunks with only 1 replica remaining
4. Coordinator commands a healthy node to replicate to another healthy node
5. System returns to full redundancy (replication factor = 2)

Example:
    Before: Chunk A on Node 1, Node 2
    Node 2 fails
    After: Chunk A on Node 1 only (UNDER-REPLICATED)
    Self-healing: Coordinator tells Node 1 to copy to Node 3
    Result: Chunk A on Node 1, Node 3 (FULLY REPLICATED)

================================================================================
COORDINATOR INTEGRATION
================================================================================

The Coordinator will be configured with node addresses:

coordinator/config.py:
    STORAGE_NODE_ADDRESSES = [
        "http://192.168.1.102:8001",
        "http://192.168.1.103:8001",
        "http://192.168.1.104:8001",
    ]
    
    REPLICATION_FACTOR = 2

The Coordinator is responsible for:
- Tracking which chunks are on which nodes
- Selecting nodes for new chunk uploads
- Running health checks every 60 seconds
- Triggering self-healing when nodes fail
- Routing download requests to available nodes

================================================================================
OPERATIONAL NOTES
================================================================================

LOGGING
--------------------------------------------------------------------------------
All operations are logged with timestamps:
- Chunk store/retrieve/delete operations
- Replication activities
- Errors and failures

View logs:
    uvicorn main:app --host 0.0.0.0 --port 8001 --log-level info

STORAGE LOCATION
--------------------------------------------------------------------------------
Chunks stored in: storage_node/chunks/
Each chunk is a file named by its chunk_id
No automatic cleanup; Coordinator manages deletions

SECURITY
--------------------------------------------------------------------------------
- Data is encrypted by client before reaching nodes
- Nodes cannot decrypt data (no keys)
- No authentication (handled by Coordinator)
- Use only on trusted local networks

================================================================================
TROUBLESHOOTING
================================================================================

Issue: Connection refused
Solution: 
    - Check server is running: curl http://localhost:8001/health
    - Verify firewall: netstat -ano | findstr :8001
    - Confirm IP: ipconfig

Issue: Module not found
Solution: pip install -r requirements.txt

Issue: Port already in use
Solution: 
    Windows: netstat -ano | findstr :8001, then taskkill /PID <PID> /F
    Linux: lsof -ti:8001 | xargs kill -9

Issue: Permission denied
Solution: Run with proper permissions or manually create chunks/ directory

================================================================================
PROJECT STATUS
================================================================================

CURRENT: Storage Node (COMPLETE)
--------------------------------------------------------------------------------
Files:
    - main.py           (Server implementation)
    - requirements.txt  (Dependencies)
    - README.md         (This document)

The Storage Node is ready for deployment across multiple machines.

NEXT: Coordinator Service
--------------------------------------------------------------------------------
The Coordinator will:
    - Maintain file and chunk metadata
    - Track node status (ONLINE/OFFLINE)
    - Handle upload/download orchestration
    - Perform health checks and self-healing

FUTURE: Client Application
--------------------------------------------------------------------------------
The Client will:
    - Provide web interface
    - Perform client-side encryption
    - Split files into chunks
    - Manage parallel uploads/downloads

================================================================================
