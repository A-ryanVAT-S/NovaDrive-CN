================================================================================
                          NOVADRIVE COORDINATOR
================================================================================

The coordinator is the brain that manages where files go, tracks node health,
and automatically fixes things when nodes fail. It doesn't store files itself,
just keeps track of everything.

================================================================================
SETUP
================================================================================

1. Install stuff:
   cd coordinator
   pip install -r requirements.txt

2. Edit config.py with your node IPs:
   STORAGE_NODE_ADDRESSES = [
       "http://192.168.1.102:8001",
       "http://192.168.1.103:8001",
       "http://192.168.1.104:8001",
   ]

3. Optional - Set storage limits per node:
   MAX_STORAGE_PER_NODE_GB = 100  # each node can only use 100GB

4. Start it:
   uvicorn main:app --host 0.0.0.0 --port 8000

================================================================================
MONITORING FROM TERMINAL
================================================================================

Check if coordinator is alive:
    curl http://localhost:8000/health

View all nodes and their status:
    curl http://localhost:8000/api/system/stats -H "Authorization: Bearer dev_token"

This shows you:
    - Which nodes are online/offline
    - How much storage each node is using (in GB)
    - How many chunks on each node
    - Total files in system

Example output:
    {
      "stats": {
        "total_files": 25,
        "total_chunks": 150,
        "total_nodes": 3,
        "online_nodes": 3
      },
      "nodes": [
        {
          "node_id": "node1",
          "address": "http://192.168.1.102:8001",
          "status": "ONLINE",
          "storage_used_gb": 12.5,
          "chunk_count": 48
        },
        ...
      ]
    }

Watch node health in real-time (Windows):
    while ($true) { curl http://localhost:8000/api/system/stats -H "Authorization: Bearer dev_token" | ConvertFrom-Json | ConvertTo-Json -Depth 5; Start-Sleep -Seconds 5; Clear-Host }

Watch node health in real-time (Linux/Mac):
    watch -n 5 'curl -s http://localhost:8000/api/system/stats -H "Authorization: Bearer dev_token" | jq'

================================================================================
WHAT IT DOES
================================================================================

Upload Flow:
1. Client asks "where should I put my 10 chunks?"
2. Coordinator picks 2 nodes for each chunk (replication factor = 2)
3. Coordinator returns list of node URLs
4. Client uploads directly to those nodes
5. Client tells coordinator "done"

Download Flow:
1. Client asks "where can I get file X?"
2. Coordinator checks which nodes have the chunks
3. Returns one healthy node URL for each chunk
4. Client downloads from those nodes

Health Monitoring:
- Every 60 seconds, pings all nodes
- Marks dead nodes as OFFLINE
- Finds chunks that lost a copy
- Commands a healthy node to replicate to another node
- System heals itself automatically

Storage Limits:
- If you set MAX_STORAGE_PER_NODE_GB in config
- Coordinator only sends chunks to nodes with space left
- Prevents any single node from filling up

================================================================================
API ENDPOINTS
================================================================================

POST /api/auth/login          Login with Firebase token
POST /api/upload/init         Start upload, get node URLs  
