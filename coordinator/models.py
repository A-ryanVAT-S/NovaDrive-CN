# Location: /coordinator/models.py
"""
Pydantic Models for API Request/Response Validation
"""

from pydantic import BaseModel, Field
from typing import List, Dict, Optional


# ==================== REQUEST MODELS ====================

class UploadInitRequest(BaseModel):
    """
    Request to initialize a file upload
    """
    filename: str = Field(..., description="Name of the file being uploaded")
    num_chunks: int = Field(..., gt=0, description="Number of chunks the file is split into")


class UploadCompleteRequest(BaseModel):
    """
    Request to mark upload as complete
    """
    file_id: str = Field(..., description="Unique identifier for the file")


class LoginRequest(BaseModel):
    """
    Request for user login (Firebase ID token)
    """
    id_token: str = Field(..., description="Firebase ID token from client")


# ==================== RESPONSE MODELS ====================

class UploadInitResponse(BaseModel):
    """
    Response with upload plan
    """
    file_id: str
    upload_plan: Dict[str, List[str]]  # {chunk_id: [node_url1, node_url2]}
    message: str


class DownloadInfoResponse(BaseModel):
    """
    Response with download information
    """
    file_id: str
    filename: str
    num_chunks: int
    download_urls: List[str]  # Ordered list of URLs for each chunk
    message: str


class FileListResponse(BaseModel):
    """
    Response with list of files
    """
    files: List[dict]
    total: int


class SystemStatsResponse(BaseModel):
    """
    Response with system statistics
    """
    stats: dict
    nodes: List[dict]


class AuthResponse(BaseModel):
    """
    Response after successful authentication
    """
    access_token: str
    user_id: str
    email: str
    message: str


class ErrorResponse(BaseModel):
    """
    Standard error response
    """
    error: str
    detail: Optional[str] = None


class SuccessResponse(BaseModel):
    """
    Generic success response
    """
    status: str
    message: str
