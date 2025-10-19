"""
Pydantic models for file download operations.
"""
from pydantic import BaseModel
from uuid import UUID
from datetime import datetime
from typing import Optional

class DownloadResponse(BaseModel):
    """Response model for file download."""
    file_id: UUID
    filename: str
    content_type: str
    size: int
    download_url: str

class MarkdownFileInfo(BaseModel):
    """Markdown file information model."""
    file_id: UUID
    filename: str
    original_filename: str
    file_path: str
    size: int
    converted_at: datetime
