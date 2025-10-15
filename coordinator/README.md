# Coordinator# Coordinator================================================================================



The brain of NovaDrive. Manages metadata, orchestrates file operations, monitors node health, and handles authentication.                          NOVADRIVE COORDINATOR



## SetupThe brain of NovaDrive. Manages metadata, orchestrates file operations, monitors node health, and handles authentication.================================================================================



```bash

pip install -r requirements.txt

```## SetupThe coordinator is the brain that manages where files go, tracks node health,



## Configurationand automatically fixes things when nodes fail. It doesn't store files itself,



### Option 1: Using .env file (Recommended)```bashjust keeps track of everything.



Copy the example:pip install -r requirements.txt

```bash

copy .env.example .env```================================================================================

```

SETUP

Edit `.env` with your settings:

```env## Configuration================================================================================

STORAGE_NODE_1=http://192.168.1.102:8001

STORAGE_NODE_2=http://192.168.1.103:8001

STORAGE_NODE_3=http://192.168.1.104:8001

FIREBASE_CREDENTIALS_PATH=your-firebase-adminsdk.jsonEdit `config.py`:1. Install stuff:

```

   cd coordinator

### Option 2: Edit config.py directly

```python   pip install -r requirements.txt

```python

STORAGE_NODE_ADDRESSES = [STORAGE_NODE_ADDRESSES = [

    "http://192.168.1.102:8001",

    "http://192.168.1.103:8001",    "http://192.168.1.102:8001",  # Your node IPs here2. Edit config.py with your node IPs:

    "http://192.168.1.104:8001",

]    "http://192.168.1.103:8001",   STORAGE_NODE_ADDRESSES = [

```

    "http://192.168.1.104:8001",       "http://192.168.1.102:8001",

### Firebase Credentials

]       "http://192.168.1.103:8001",

1. Download service account JSON from Firebase Console

2. Place in coordinator folder       "http://192.168.1.104:8001",

3. Update filename in `.env` or `config.py`

4. **Never commit this file to git!** (already in .gitignore)REPLICATION_FACTOR = 2   ]



## RunMAX_STORAGE_PER_NODE_GB = 100  # Optional



```bash```3. Optional - Set storage limits per node:

uvicorn main:app --host 0.0.0.0 --port 8000

```   MAX_STORAGE_PER_NODE_GB = 100  # each node can only use 100GB



## MonitorAdd Firebase credentials:



Terminal monitor:- Download service account JSON from Firebase Console4. Start it:

```bash

python monitor.py- Save as `firebase_credentials.json` in this folder   uvicorn main:app --host 0.0.0.0 --port 8000

```

- Or set path in `config.py`

API docs: http://localhost:8000/docs

================================================================================

## What It Does

## RunMONITORING FROM TERMINAL

- Tracks which chunks are on which nodes

- Assigns nodes for new uploads================================================================================

- Returns node URLs for downloads

- Checks node health every 60s```bash

- Triggers self-healing when needed

- Verifies Firebase auth tokensuvicorn main:app --host 0.0.0.0 --port 8000Check if coordinator is alive:

- Manages storage limits

```    curl http://localhost:8000/health



## MonitorView all nodes and their status:

    curl http://localhost:8000/api/system/stats -H "Authorization: Bearer dev_token"

Terminal monitor:

```bashThis shows you:

python monitor.py    - Which nodes are online/offline

```    - How much storage each node is using (in GB)

    - How many chunks on each node

API docs:    - Total files in system

http://localhost:8000/docs

Example output:

## What It Does    {

      "stats": {

- Tracks which chunks are on which nodes        "total_files": 25,

- Assigns nodes for new uploads        "total_chunks": 150,

- Returns node URLs for downloads        "total_nodes": 3,

- Checks node health every 60s        "online_nodes": 3

- Triggers self-healing when needed      },

- Verifies Firebase auth tokens      "nodes": [

- Manages storage limits        {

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
