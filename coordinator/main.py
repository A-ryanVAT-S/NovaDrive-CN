# coordinator/main.py
# Main coordinator server

import uuid
import logging
import asyncio
from contextlib import asynccontextmanager
from typing import List

from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware

from . import config
from . import database as db
from . import node_manager
from . import auth
from .models import (
    UploadInitRequest,
    UploadCompleteRequest,
    LoginRequest,
    UploadInitResponse,
    DownloadInfoResponse,
    FileListResponse,
    SystemStatsResponse,
    AuthResponse,
    ErrorResponse,
    SuccessResponse
)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("=" * 50)
    logger.info("NovaDrive Coordinator Starting")
    logger.info("=" * 50)
    
    auth.initialize_firebase()
    db.initialize_nodes(config.STORAGE_NODE_ADDRESSES)
    logger.info(f"Monitoring {len(config.STORAGE_NODE_ADDRESSES)} nodes")
    
    health_check_task = asyncio.create_task(node_manager.run_health_checks())
    logger.info(f"Replication factor: {config.REPLICATION_FACTOR}")
    if config.MAX_STORAGE_PER_NODE_GB:
        logger.info(f"Storage limit per node: {config.MAX_STORAGE_PER_NODE_GB}GB")
    logger.info("Coordinator ready")
    logger.info("=" * 50)
    
    yield
    
    # Shutdown
    logger.info("Shutting down...")
    health_check_task.cancel()
    try:
        await health_check_task
    except asyncio.CancelledError:
        pass


app = FastAPI(
    title="NovaDrive Coordinator",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==================== AUTHENTICATION ENDPOINTS ====================

@app.post("/api/auth/login", response_model=AuthResponse, tags=["Authentication"])
async def login(request: LoginRequest):
    """
    Authenticate user with Firebase ID token
    
    The client should first authenticate with Firebase on the frontend,
    then send the ID token to this endpoint for verification.
    """
    try:
        # Verify the Firebase token
        user_info = auth.verify_firebase_token(request.id_token)
        
        logger.info(f"User logged in: {user_info.get('email')}")
        
        return AuthResponse(
            access_token=request.id_token,  # Client will use this for subsequent requests
            user_id=user_info.get("uid"),
            email=user_info.get("email", ""),
            message="Authentication successful"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Login error: {str(e)}")
        raise HTTPException(status_code=500, detail="Authentication failed")


# ==================== FILE UPLOAD ENDPOINTS ====================

@app.post("/api/upload/init", response_model=UploadInitResponse, tags=["Upload"])
async def initialize_upload(
    request: UploadInitRequest,
    user: dict = Depends(auth.require_auth)
):
    """
    Initialize a file upload
    
    This endpoint creates a file record and generates an upload plan.
    The plan tells the client exactly where to upload each chunk.
    
    Flow:
    1. Client sends filename and number of chunks
    2. Coordinator creates file record
    3. For each chunk, Coordinator selects nodes for replicas
    4. Coordinator returns upload URLs for all chunks
    5. Client uploads chunks in parallel to specified nodes
    """
    try:
        # Generate unique file ID
        file_id = str(uuid.uuid4())
        
        logger.info(
            f"Initializing upload: {request.filename} "
            f"({request.num_chunks} chunks) for user {user.get('uid')}"
        )
        
        # Create file record
        db.create_file_record(
            file_id=file_id,
            filename=request.filename,
            num_chunks=request.num_chunks,
            user_id=user.get("uid")
        )
        
        # Generate upload plan for each chunk
        upload_plan = {}
        
        for chunk_index in range(request.num_chunks):
            # Generate unique chunk ID
            chunk_id = f"{file_id}_chunk_{chunk_index}"
            
            try:
                # Select nodes for this chunk's replicas
                selected_nodes = node_manager.select_nodes_for_replica()
                
                # Create chunk record
                db.create_chunk_record(
                    chunk_id=chunk_id,
                    file_id=file_id,
                    chunk_index=chunk_index,
                    replica_locations=selected_nodes
                )
                
                # Add chunk to file's chunk list
                db.add_chunk_to_file(file_id, chunk_id)
                
                # Build upload URLs for this chunk
                upload_urls = [
                    f"{node_addr}/chunks/{chunk_id}"
                    for node_addr in selected_nodes
                ]
                
                upload_plan[chunk_id] = upload_urls
                
            except ValueError as e:
                # Not enough nodes available
                logger.error(f"Failed to select nodes for chunk {chunk_index}: {str(e)}")
                db.update_file_status(file_id, "FAILED")
                raise HTTPException(
                    status_code=503,
                    detail=str(e)
                )
        
        logger.info(f"Upload plan created for file {file_id} with {len(upload_plan)} chunks")
        
        return UploadInitResponse(
            file_id=file_id,
            upload_plan=upload_plan,
            message=f"Upload initialized. Please upload {request.num_chunks} chunks."
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error initializing upload: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to initialize upload")


@app.post("/api/upload/complete", response_model=SuccessResponse, tags=["Upload"])
async def complete_upload(
    request: UploadCompleteRequest,
    user: dict = Depends(auth.require_auth)
):
    """
    Mark a file upload as complete
    
    Client calls this after successfully uploading all chunks.
    Coordinator updates the file status to UPLOADED.
    """
    try:
        file_record = db.get_file(request.file_id)
        
        if not file_record:
            raise HTTPException(status_code=404, detail="File not found")
        
        # Verify file belongs to user
        if file_record["user_id"] != user.get("uid"):
            raise HTTPException(status_code=403, detail="Access denied")
        
        # Update file status
        db.update_file_status(request.file_id, "UPLOADED")
        
        logger.info(f"Upload completed for file {request.file_id}: {file_record['filename']}")
        
        return SuccessResponse(
            status="success",
            message=f"File '{file_record['filename']}' uploaded successfully"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error completing upload: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to complete upload")


# ==================== FILE DOWNLOAD ENDPOINTS ====================

@app.get("/api/download/info/{file_id}", response_model=DownloadInfoResponse, tags=["Download"])
async def get_download_info(
    file_id: str,
    user: dict = Depends(auth.require_auth)
):
    """
    Get download information for a file
    
    Returns an ordered list of URLs where the client can download each chunk.
    The client should download chunks in order, decrypt them, and reassemble the file.
    
    Flow:
    1. Client requests download info for a file
    2. Coordinator verifies file exists and user has access
    3. Coordinator finds a healthy node for each chunk
    4. Coordinator returns ordered list of download URLs
    5. Client downloads chunks in order and reassembles file
    """
    try:
        # Get file metadata
        file_record = db.get_file(file_id)
        
        if not file_record:
            raise HTTPException(status_code=404, detail="File not found")
        
        # Verify file belongs to user
        if file_record["user_id"] != user.get("uid"):
            raise HTTPException(status_code=403, detail="Access denied")
        
        # Check if file upload is complete
        if file_record["status"] != "UPLOADED":
            raise HTTPException(
                status_code=400,
                detail=f"File is not ready for download. Status: {file_record['status']}"
            )
        
        # Get all chunks for this file (sorted by chunk_index)
        chunks = db.get_chunks_for_file(file_id)
        
        if not chunks:
            raise HTTPException(status_code=404, detail="No chunks found for file")
        
        # Build download URLs
        download_urls = []
        
        for chunk in chunks:
            chunk_id = chunk["chunk_id"]
            
            # Select one healthy node that has this chunk
            node_addr = node_manager.select_node_for_download(chunk_id)
            
            if not node_addr:
                logger.error(f"No available nodes for chunk {chunk_id}")
                raise HTTPException(
                    status_code=503,
                    detail=f"Chunk {chunk['chunk_index']} is currently unavailable"
                )
            
            # Build download URL
            download_url = f"{node_addr}/chunks/{chunk_id}"
            download_urls.append(download_url)
        
        logger.info(
            f"Download info provided for file {file_id} "
            f"({file_record['filename']}) to user {user.get('uid')}"
        )
        
        return DownloadInfoResponse(
            file_id=file_id,
            filename=file_record["filename"],
            num_chunks=len(chunks),
            download_urls=download_urls,
            message=f"Download {len(chunks)} chunks in order"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting download info: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to get download information")


# ==================== FILE MANAGEMENT ENDPOINTS ====================

@app.get("/api/files", response_model=FileListResponse, tags=["Files"])
async def list_files(user: dict = Depends(auth.require_auth)):
    """
    List all files owned by the authenticated user
    """
    try:
        user_id = user.get("uid")
        files = db.get_all_files(user_id=user_id)
        
        # Format file information
        file_list = [
            {
                "file_id": f["file_id"],
                "filename": f["filename"],
                "num_chunks": f["num_chunks"],
                "status": f["status"],
                "upload_time": f["upload_time"],
            }
            for f in files
        ]
        
        return FileListResponse(
            files=file_list,
            total=len(file_list)
        )
        
    except Exception as e:
        logger.error(f"Error listing files: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to list files")


@app.delete("/api/files/{file_id}", response_model=SuccessResponse, tags=["Files"])
async def delete_file(file_id: str, user: dict = Depends(auth.require_auth)):
    """
    Delete a file and all its chunks
    
    This removes the metadata from the Coordinator.
    Note: Actual chunk deletion from Storage Nodes should be implemented
    as a background cleanup task for production systems.
    """
    try:
        file_record = db.get_file(file_id)
        
        if not file_record:
            raise HTTPException(status_code=404, detail="File not found")
        
        # Verify file belongs to user
        if file_record["user_id"] != user.get("uid"):
            raise HTTPException(status_code=403, detail="Access denied")
        
        # Delete file and all its chunks from metadata
        success = db.delete_file(file_id)
        
        if not success:
            raise HTTPException(status_code=500, detail="Failed to delete file")
        
        logger.info(f"File {file_id} ({file_record['filename']}) deleted by user {user.get('uid')}")
        
        return SuccessResponse(
            status="success",
            message=f"File '{file_record['filename']}' deleted successfully"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting file: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to delete file")


# ==================== SYSTEM STATUS ENDPOINTS ====================

@app.get("/api/system/stats", response_model=SystemStatsResponse, tags=["System"])
async def get_system_stats(user: dict = Depends(auth.require_auth)):
    """
    Get system statistics and node status
    Useful for monitoring and administration
    """
    try:
        stats = db.get_system_stats()
        nodes = node_manager.get_node_statistics()
        
        return SystemStatsResponse(
            stats=stats,
            nodes=nodes
        )
        
    except Exception as e:
        logger.error(f"Error getting system stats: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to get system statistics")


@app.get("/health", tags=["System"])
async def health_check():
    """
    Coordinator health check
    """
    return {
        "status": "ok",
        "service": "NovaDrive Coordinator",
        "version": "1.0.0"
    }


@app.get("/", tags=["System"])
async def root():
    """
    Root endpoint with service information
    """
    return {
        "service": "NovaDrive Coordinator",
        "version": "1.0.0",
        "description": "Central coordinator for distributed file storage",
        "endpoints": {
            "auth": "/api/auth/login",
            "upload_init": "/api/upload/init",
            "upload_complete": "/api/upload/complete",
            "download_info": "/api/download/info/{file_id}",
            "list_files": "/api/files",
            "delete_file": "/api/files/{file_id}",
            "system_stats": "/api/system/stats"
        }
    }
