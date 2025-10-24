# NovaDrive

Distributed file storage system with automatic replication, self-healing, and Firebase authentication.

## Architecture

```
┌─────────────┐
│   Client    │  React web app with Firebase auth
│  (Browser)  │  Uploads/downloads files
└──────┬──────┘
       │
       ▼
┌─────────────────────────────────────────┐
│         Coordinator (Port 8000)         │  Brain of the system
│  • Manages metadata                     │  Tracks where everything is
│  • Orchestrates uploads/downloads       │  Tells client where to send chunks
│  • Health monitoring (every 60s)        │  Watches node health
│  • Auto self-healing                    │  Fixes replication when nodes fail
│  • Firebase token verification          │  Authenticates users
└────────┬──────────┬──────────┬──────────┘
         │          │          │
    ┌────▼───┐ ┌───▼────┐ ┌───▼────┐
    │ Node 1 │ │ Node 2 │ │ Node 3 │  Storage workers
    │  8001  │ │  8001  │ │  8001  │  Store encrypted chunks
    └────────┘ └────────┘ └────────┘
```

### How It Works

**Upload:**
1. Client splits file into 1MB chunks
2. Coordinator picks 2 nodes per chunk (replication factor)
3. Client uploads chunks directly to nodes
4. Each chunk stored on 2 different nodes

**Download:**
1. Client asks coordinator for chunk locations
2. Coordinator returns healthy node for each chunk
3. Client downloads chunks from nodes
4. Client reassembles original file

**Self-Healing:**
- Coordinator checks node health every 60 seconds
- Finds chunks with less than 2 copies
- Commands healthy nodes to replicate missing chunks
- System maintains replication factor automatically

## Quick Start

### Prerequisites
- Python 3.8+
- Node.js 16+
- Firebase account (for authentication)

### 1. Storage Nodess

Start 3 nodes on different machines (or same machine with different ports):

```bash
cd storage_node
pip install -r requirements.txt

# Node 1
python main.py --node-id node1 --port 8001

# Node 2 (different terminal/machine)
python main.py --node-id node2 --port 8002

# Node 3 (different terminal/machine)
python main.py --node-id node3 --port 8003
```

### 2. Coordinator

```bash
cd coordinator
pip install -r requirements.txt

# Edit config.py with your node IPs
# STORAGE_NODE_ADDRESSES = ["http://192.168.1.102:8001", ...]

# Run the coordinator
uvicorn main:app --host 0.0.0.0 --port 8000
```

### 3. Web Client

```bash
cd client
npm install
npm run dev
```

Open http://localhost:5173

### 4. Firebase Setup

1. Create project at https://console.firebase.google.com
2. Enable Email/Password, Phone, and Google authentication
3. Get web app config and add to `client/.env`
4. Download service account JSON for coordinator
5. Place JSON in `coordinator/` folder
6. Update path in `coordinator/.env`

**Security Note:** Never commit Firebase credentials or `.env` files to git!


## Configuration

### Coordinator (`coordinator/config.py`)

```python
# Your storage nodes
STORAGE_NODE_ADDRESSES = [
    "http://192.168.1.102:8001",
    "http://192.168.1.103:8001", 
    "http://192.168.1.104:8001",
]

REPLICATION_FACTOR = 2              # Chunks per node
HEALTH_CHECK_INTERVAL_SECONDS = 60  # How often to check nodes
MAX_STORAGE_PER_NODE_GB = 100       # Optional storage limit
```

### Client (`client/.env`)

Already configured with your Firebase credentials. Change `VITE_API_URL` if coordinator is on different machine.

## Features

**Authentication:**
- Email/Password sign-in and sign-up
- Phone authentication with OTP
- Google OAuth sign-in
- Secure token-based sessions

**Storage:**
- Automatic file chunking (1MB chunks)
- Replication factor 2 (each chunk on 2 nodes)
- Storage limits per node (configurable)
- Direct client-to-node transfers

**Reliability:**
- Auto health checks every 60 seconds
- Self-healing when nodes fail
- Maintains replication factor automatically
- Graceful handling of node failures

**Monitoring:**
- Real-time system stats
- Node status (online/offline)
- Storage usage per node
- Terminal monitor script

## Usage

### Upload File
1. Login with Email/Phone/Google
2. Click "Choose a file"
3. Select file
4. Click "Upload"
5. Progress bar shows upload status

### Download File
1. Find file in list
2. Click download icon
3. File downloads to browser

### Monitor System
- Web UI: Right panel shows live stats
- Terminal: `cd coordinator && python monitor.py`
- API: `curl http://localhost:8000/api/system/stats`

## Project Structure

```
NovaDrive/
├── storage_node/        # Storage worker nodes
│   ├── main.py          # Node server
│   └── requirements.txt
├── coordinator/         # Central metadata server
│   ├── main.py          # API server
│   ├── config.py        # Configuration
│   ├── database.py      # In-memory metadata
│   ├── node_manager.py  # Health checks
│   ├── auth.py          # Firebase auth
│   ├── models.py        # API models
│   ├── monitor.py       # Terminal monitoring
│   └── requirements.txt
└── client/              # React web app
    ├── src/
    │   ├── components/  # UI components
    │   ├── services/    # Auth service
    │   ├── api/         # API client
    │   └── utils/       # File utilities
    └── package.json
```

## Terminal Commands

**Check health:**
```bash
curl http://localhost:8000/health
```

**System stats:**
```bash
curl http://localhost:8000/api/system/stats -H "Authorization: Bearer dev_token"
```

**Monitor (live):**
```bash
cd coordinator
python monitor.py
```

## Ports

- **8000** - Coordinator
- **8001** - Storage Nodes (all 3)
- **5173** - Web Client (dev mode)

## Notes

- Coordinator stores metadata in memory (use database for production)
- Storage nodes are stateless (no database needed)
- Firebase authentication is optional (works in dev mode without it)
- All code uses minimal comments (clean and simple)
- Designed for learning and small deployments

## Development

**Run tests:**
```bash
# Start all services first, then test via web UI
```

**Build client:**
```bash
cd client
npm run build
```

**Production:**
- Use real database for coordinator metadata
- Enable HTTPS
- Set proper CORS origins
- Use environment variables for secrets
- Add proper logging and monitoring

---

Built with Python (FastAPI), React (Vite), and Firebase.
