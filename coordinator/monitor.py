# coordinator/monitor.py
# Simple terminal monitoring script

import requests
import time
import os
from datetime import datetime

COORDINATOR_URL = "http://localhost:8000"
AUTH_TOKEN = "dev_token"  # Use real token in production


def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')


def get_stats():
    try:
        response = requests.get(
            f"{COORDINATOR_URL}/api/system/stats",
            headers={"Authorization": f"Bearer {AUTH_TOKEN}"}
        )
        if response.status_code == 200:
            return response.json()
        else:
            return None
    except Exception as e:
        return {"error": str(e)}


def format_gb(bytes_val):
    if bytes_val is None:
        return "N/A"
    return f"{bytes_val:.2f} GB"


def print_stats(data):
    if "error" in data:
        print(f"ERROR: {data['error']}")
        return
    
    print("=" * 70)
    print(f"NOVADRIVE COORDINATOR MONITOR - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 70)
    print()
    
    # Overall stats
    stats = data.get("stats", {})
    print("SYSTEM STATS:")
    print(f"  Total Files:   {stats.get('total_files', 0)}")
    print(f"  Total Chunks:  {stats.get('total_chunks', 0)}")
    print(f"  Total Nodes:   {stats.get('total_nodes', 0)}")
    print(f"  Online Nodes:  {stats.get('online_nodes', 0)}")
    print()
    
    # Node details
    nodes = data.get("nodes", [])
    print("NODE STATUS:")
    print("-" * 70)
    print(f"{'NODE ID':<15} {'STATUS':<10} {'STORAGE':<15} {'CHUNKS':<10} {'ADDRESS':<20}")
    print("-" * 70)
    
    for node in nodes:
        node_id = node.get('node_id', 'N/A')
        status = node.get('status', 'UNKNOWN')
        storage = format_gb(node.get('storage_used_gb'))
        chunks = node.get('chunk_count', 0)
        addr = node.get('address', 'N/A').replace('http://', '')
        
        # Color coding
        status_str = f"✓ {status}" if status == "ONLINE" else f"✗ {status}"
        
        print(f"{node_id:<15} {status_str:<10} {storage:<15} {chunks:<10} {addr:<20}")
    
    print("-" * 70)
    print()
    print("Press Ctrl+C to exit")


def main():
    print("Starting NovaDrive Monitor...")
    print("Connecting to coordinator at", COORDINATOR_URL)
    time.sleep(1)
    
    try:
        while True:
            clear_screen()
            data = get_stats()
            print_stats(data)
            time.sleep(5)  # Refresh every 5 seconds
    except KeyboardInterrupt:
        print("\nMonitor stopped.")


if __name__ == "__main__":
    main()
