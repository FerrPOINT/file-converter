"""
File upload API endpoints.
"""
from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
import uuid
import os
from pathlib import Path
import logging

from app.config import UPLOAD_DIR, MAX_FILE_SIZE, SUPPORTED_EXTENSIONS
from app.models.upload import FileUploadResponse
from app.services.validation_service import ValidationService
from app.services.file_service import FileService

router = APIRouter()
logger = logging.getLogger(__name__)

@router.post("/upload-simple")
async def upload_file_simple(file: UploadFile = File(...)):
    """Simple upload endpoint for testing"""
    try:
        logger.info(f"Simple upload - filename: {file.filename}")
        logger.info(f"Simple upload - size: {file.size}")
        logger.info(f"Simple upload - content_type: {file.content_type}")
        
        # Just return basic info
        return {
            "filename": file.filename,
            "size": file.size,
            "content_type": file.content_type,
            "status": "received"
        }
    except Exception as e:
        logger.error(f"Simple upload error: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/upload", response_model=FileUploadResponse)
async def upload_file(file: UploadFile = File(...)):
    """
    Upload a file for conversion.
    
    Args:
        file: The file to upload
        
    Returns:
        FileUploadResponse: Information about the uploaded file
        
    Raises:
        HTTPException: If file validation fails
    """
    try:
        logger.info(f"Received upload request for file: {file.filename}")
        logger.info(f"File size: {file.size}")
        logger.info(f"File content type: {file.content_type}")
        
        # Validate file
        validation_service = ValidationService()
        validation_result = await validation_service.validate_file(file)
        
        if not validation_result.is_valid:
            raise HTTPException(
                status_code=400,
                detail=f"File validation failed: {validation_result.error_message}"
            )
        
        # Save file
        file_service = FileService()
        file_info = await file_service.save_uploaded_file(file)
        
        logger.info(f"File uploaded successfully: {file_info.filename} (ID: {file_info.file_id})")
        
        return FileUploadResponse(
            file_id=file_info.file_id,
            filename=file_info.filename,
            size=file_info.size,
            status="uploaded"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error uploading file: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail="Internal server error during file upload"
        )
