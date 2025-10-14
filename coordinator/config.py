# coordinator/config.py

# Your Storage Nodes
# Change these to match your actual node IPs
STORAGE_NODE_ADDRESSES = [
    "http://192.168.1.102:8001",
    "http://192.168.1.103:8001",
    "http://192.168.1.104:8001",
]

# How many copies of each chunk (2 = survives 1 node failure)
REPLICATION_FACTOR = 2

# Max storage each node can use (in GB)
# Set to None for unlimited, or a number like 100 to limit to 100GB
MAX_STORAGE_PER_NODE_GB = 20  # Change to 100 to limit nodes to 100GB each

# Health monitoring
HEALTH_CHECK_INTERVAL = 60  # seconds between checks
HEALTH_CHECK_TIMEOUT = 5    # seconds to wait for node response

# Server settings
COORDINATOR_HOST = "0.0.0.0"
COORDINATOR_PORT = 8000

# Firebase auth (optional, leave as-is for dev mode)
FIREBASE_CREDENTIALS_PATH = "firebase-credentials.json"
FIREBASE_API_KEY = "your-firebase-api-key"
