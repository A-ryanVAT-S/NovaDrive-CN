# coordinator/models.py
# API request/response models

from pydantic import BaseModel, Field
from typing import List, Dict, Optional


# Requests

class UploadInitRequest(BaseModel):
    filename: str = Field(..., description="Name of the file")
    num_chunks: int = Field(..., gt=0, description="How many chunks")


class UploadCompleteRequest(BaseModel):
    file_id: str = Field(..., description="File ID")


class LoginRequest(BaseModel):
    id_token: str = Field(..., description="Firebase token from client")


# Responses

class UploadInitResponse(BaseModel):
    file_id: str
    upload_plan: Dict[str, List[str]]  # {chunk_id: [url1, url2]}
    message: str


class DownloadInfoResponse(BaseModel):
    file_id: str
    filename: str
    num_chunks: int
    download_urls: List[str]  # URLs for each chunk in order
    message: str


class FileListResponse(BaseModel):
    files: List[dict]
    total: int


class SystemStatsResponse(BaseModel):
    stats: dict
    nodes: List[dict]


class AuthResponse(BaseModel):
    access_token: str
    user_id: str
    email: str
    message: str


class ErrorResponse(BaseModel):
    error: str
    detail: Optional[str] = None


class SuccessResponse(BaseModel):
    status: str
    message: str
