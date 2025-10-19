"""
Pydantic models for document conversion operations.
"""
from pydantic import BaseModel
from uuid import UUID
from datetime import datetime
from typing import Optional

class ConversionRequest(BaseModel):
    """Request model for document conversion."""
    file_id: UUID

class ConversionResponse(BaseModel):
    """Response model for document conversion."""
    file_id: UUID
    conversion_status: str
    markdown_file_id: UUID
    processing_time: float
    converted_at: Optional[datetime] = None

class ConversionResult(BaseModel):
    """Result model for conversion operation."""
    success: bool
    markdown_file_id: Optional[UUID] = None
    error_message: Optional[str] = None
