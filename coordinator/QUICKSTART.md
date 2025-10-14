NOVADRIVE COORDINATOR - QUICKSTART

Step 1: Install
    cd coordinator
    pip install -r requirements.txt

Step 2: Configure
    Edit config.py
    Set your node IPs in STORAGE_NODE_ADDRESSES

Step 3: Run
    uvicorn main:app --host 0.0.0.0 --port 8000

Step 4: Check
    curl http://localhost:8000/health

Step 5: Monitor (optional)
    python monitor.py
    This shows node health, storage usage, and chunk counts in real-time

Done! Coordinator is running on port 8000.
View docs at: http://localhost:8000/docs
