"""
Pydantic models for file upload operations.
"""
from pydantic import BaseModel
from uuid import UUID
from datetime import datetime
from typing import Optional

class FileUploadResponse(BaseModel):
    """Response model for file upload."""
    file_id: UUID
    filename: str
    size: int
    status: str
    uploaded_at: Optional[datetime] = None

class FileInfo(BaseModel):
    """File information model."""
    file_id: UUID
    filename: str
    size: int
    file_path: str
    content_type: str
    uploaded_at: datetime
