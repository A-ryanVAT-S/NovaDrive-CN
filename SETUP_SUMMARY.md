# NovaDrive - Complete Setup Summary

## What You Have

A complete distributed file storage system with:
- **3 Storage Nodes** (workers that store encrypted file chunks)
- **1 Coordinator** (brain that manages everything)
- **Replication Factor: 2** (each chunk stored on 2 nodes)
- **Auto self-healing** (system fixes itself when nodes fail)
- **Storage limits** (configurable max storage per node)
- **Terminal monitoring** (watch node health in real-time)

## File Structure

```
NovaDrive/
├── storage_node/
│   ├── main.py              # Storage node server
│   ├── requirements.txt     # Dependencies
│   └── README.md            # Storage node docs
│
└── coordinator/
    ├── main.py              # Coordinator server
    ├── config.py            # Configuration
    ├── database.py          # Metadata storage
    ├── node_manager.py      # Health checks & node selection
    ├── models.py            # API models
    ├── auth.py              # Firebase auth
    ├── monitor.py           # Terminal monitoring script
    ├── requirements.txt     # Dependencies
    ├── README.md            # Full docs
    └── QUICKSTART.md        # Quick setup guide
```

## Quick Start

### Start Storage Nodes (on 3 machines)

```bash
cd storage_node
pip install -r requirements.txt

# Node 1
python main.py --node-id node1 --port 8001

# Node 2
python main.py --node-id node2 --port 8001

# Node 3
python main.py --node-id node3 --port 8001
```

### Start Coordinator

```bash
cd coordinator
pip install -r requirements.txt

# Edit config.py with your node IPs first!
uvicorn main:app --host 0.0.0.0 --port 8000
```

### Monitor System

Option 1 - Simple Python script:
```bash
python monitor.py
```

Option 2 - Direct curl:
```bash
curl http://localhost:8000/api/system/stats -H "Authorization: Bearer dev_token"
```

## Key Features

### Storage Limits
Set in `coordinator/config.py`:
```python
MAX_STORAGE_PER_NODE_GB = 100  # Each node limited to 100GB
```

Coordinator automatically:
- Checks available space before assigning chunks
- Only sends chunks to nodes with space
- Returns error if all nodes are full

### Health Monitoring
Coordinator checks every 60 seconds:
- Pings all nodes
- Marks dead nodes as OFFLINE
- Finds under-replicated chunks
- Commands healthy nodes to replicate

### Authentication
Works in two modes:
1. **Dev mode** - No Firebase needed, auto-accepts all requests
2. **Production** - Firebase authentication required

To use Firebase:
- Put credentials in `coordinator/firebase_credentials.json`
- Set path in `config.py`: `FIREBASE_CREDENTIALS_PATH = "firebase_credentials.json"`

## How It Works

### Upload Flow
1. Client: "I have a file with 10 chunks"
2. Coordinator: "Here's where to upload each chunk" (picks 2 nodes per chunk)
3. Client: Uploads chunks directly to nodes
4. Client: "Done uploading"
5. Coordinator: Marks file as UPLOADED

### Download Flow
1. Client: "I want file X"
2. Coordinator: "Here's one URL for each chunk" (picks healthy nodes)
3. Client: Downloads chunks from nodes
4. Client: Decrypts and reassembles file

### Self-Healing
- Every 60s: Check which nodes are alive
- Find chunks with < 2 copies
- Pick a node that has the chunk
- Pick a node that needs the chunk
- Tell first node to replicate to second node
- System maintains replication factor automatically

## Terminal Commands

Check coordinator health:
```bash
curl http://localhost:8000/health
```

View system stats:
```bash
curl http://localhost:8000/api/system/stats -H "Authorization: Bearer dev_token"
```

Watch in real-time (Windows PowerShell):
```powershell
while ($true) { 
    curl http://localhost:8000/api/system/stats -H "Authorization: Bearer dev_token" | ConvertFrom-Json | ConvertTo-Json -Depth 5
    Start-Sleep -Seconds 5
    Clear-Host 
}
```

Watch in real-time (Linux/Mac):
```bash
watch -n 5 'curl -s http://localhost:8000/api/system/stats -H "Authorization: Bearer dev_token" | jq'
```

## Configuration

### Coordinator (`coordinator/config.py`)
```python
STORAGE_NODE_ADDRESSES = [
    "http://192.168.1.102:8001",  # Your actual node IPs
    "http://192.168.1.103:8001",
    "http://192.168.1.104:8001",
]

REPLICATION_FACTOR = 2              # How many copies of each chunk
HEALTH_CHECK_INTERVAL_SECONDS = 60  # How often to check nodes
MAX_STORAGE_PER_NODE_GB = None      # Set to limit node storage (e.g., 100)
```

## Notes

- All code comments are simple and practical
- No verbose docstrings, just what you need
- Firebase is optional, works in dev mode without it
- Storage nodes are stateless (no database needed)
- Coordinator stores metadata in memory (use real DB for production)
- Terminal monitoring shows live stats every 5 seconds
- System automatically handles node failures

## What's Different From Standard Implementations

This is intentionally simplified:
- No Kubernetes/Docker (runs directly)
- No complex deployment (just start processes)
- No external databases (in-memory for now)
- Comments are casual, not formal
- Docs are minimal and practical
- Everything can be monitored from terminal

Perfect for learning, testing, or small deployments.
