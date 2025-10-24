# Location: /storage_node/main.py
"""
NovaDrive Storage Node
----------------------
A node that:
  - Stores encrypted data chunks locally
  - Reports disk and storage metrics
  - Handles replication on request
  - Responds to health checks from the Coordinator
"""

from fastapi import FastAPI, File, UploadFile, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from contextlib import asynccontextmanager
import os
import shutil
import httpx
import logging
from typing import Optional

# setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

CHUNK_DIR = "chunks"

class ReplicateRequest(BaseModel):
    chunk_id: str
    destination_address: str


# create chunk directory at startup using lifespan
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    if not os.path.exists(CHUNK_DIR):
        os.makedirs(CHUNK_DIR)
        logger.info(f"Created chunks directory: {os.path.abspath(CHUNK_DIR)}")
    else:
        logger.info(f"Chunks directory found: {os.path.abspath(CHUNK_DIR)}")
    yield
    # Shutdown (cleanup code can go here if needed)

app = FastAPI(title="NovaDrive Storage Node", lifespan=lifespan)

# Add CORS middleware to allow browser uploads
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# store a chunk
@app.put("/chunks/{chunk_id}")
async def store_chunk(chunk_id: str, request: Request):
    file_path = os.path.join(CHUNK_DIR, chunk_id)
    try:
        data = await request.body()
        with open(file_path, "wb") as f:
            f.write(data)
        return {"status": "success", "chunk_id": chunk_id, "size_bytes": len(data)}
    except Exception as e:
        logger.error(f"Failed to store chunk {chunk_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# retrieve a chunk
@app.get("/chunks/{chunk_id}")
async def retrieve_chunk(chunk_id: str):
    file_path = os.path.join(CHUNK_DIR, chunk_id)
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Chunk not found")
    return FileResponse(path=file_path, media_type="application/octet-stream", filename=chunk_id)


# delete a chunk
@app.delete("/chunks/{chunk_id}")
async def delete_chunk(chunk_id: str):
    file_path = os.path.join(CHUNK_DIR, chunk_id)
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Chunk not found")
    try:
        os.remove(file_path)
        return {"status": "success", "chunk_id": chunk_id}
    except Exception as e:
        logger.error(f"Failed to delete chunk {chunk_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# health and storage metrics
@app.get("/health")
async def health_check():
    try:
        total, used, free = shutil.disk_usage(os.path.abspath(CHUNK_DIR))
        chunk_files = [f for f in os.listdir(CHUNK_DIR) if os.path.isfile(os.path.join(CHUNK_DIR, f))]
        size = sum(os.path.getsize(os.path.join(CHUNK_DIR, f)) for f in chunk_files)
        return {
            "status": "ok",
            "metrics": {
                "chunk_count": len(chunk_files),
                "chunks_size_mb": round(size / (1024 * 1024), 2),
                "disk_total_gb": round(total / (1024**3), 2),
                "disk_used_gb": round(used / (1024**3), 2),
                "disk_free_gb": round(free / (1024**3), 2),
                "disk_usage_percent": round((used / total) * 100, 2),
            },
        }
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return JSONResponse(status_code=500, content={"status": "error", "message": str(e)})


# replicate a chunk to another node
@app.post("/replicate")
async def replicate_chunk(request: ReplicateRequest):
    chunk_id = request.chunk_id
    destination = request.destination_address
    path = os.path.join(CHUNK_DIR, chunk_id)

    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="Chunk not found locally")

    try:
        with open(path, "rb") as f:
            data = f.read()

        async with httpx.AsyncClient(timeout=30.0) as client:
            res = await client.put(f"{destination}/chunks/{chunk_id}", content=data, headers={"Content-Type": "application/octet-stream"})

        if res.status_code == 200:
            return {"status": "success", "chunk_id": chunk_id, "destination": destination}
        else:
            raise HTTPException(status_code=res.status_code, detail="Replication failed")
    except Exception as e:
        logger.error(f"Replication error for {chunk_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# basic info endpoint
@app.get("/")
async def root():
    chunk_count = len([f for f in os.listdir(CHUNK_DIR) if os.path.isfile(os.path.join(CHUNK_DIR, f))])
    return {
        "service": "NovaDrive Storage Node",
        "version": "1.0",
        "status": "running",
        "chunk_count": chunk_count,
    }

if __name__ == "__main__":
    import argparse
    import uvicorn
    
    parser = argparse.ArgumentParser(description="NovaDrive Storage Node")
    parser.add_argument("--node-id", type=str, required=True, help="Unique node identifier")
    parser.add_argument("--port", type=int, required=True, help="Port to run the storage node on")
    parser.add_argument("--host", type=str, default="0.0.0.0", help="Host to bind to (default: 0.0.0.0)")
    
    args = parser.parse_args()
    
    logger.info(f"Starting NovaDrive Storage Node '{args.node_id}' on {args.host}:{args.port}")
    
    uvicorn.run(app, host=args.host, port=args.port)
