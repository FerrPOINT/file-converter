"""
File download API endpoints.
"""
from fastapi import APIRouter, HTTPException, Path
from fastapi.responses import FileResponse
import logging
from pathlib import Path as PathLib

from app.services.file_service import FileService

router = APIRouter()
logger = logging.getLogger(__name__)

@router.get("/download/{file_id}")
async def download_file(file_id: str = Path(..., description="ID of the converted file")):
    """
    Download a converted Markdown file.
    
    Args:
        file_id: ID of the converted file
        
    Returns:
        FileResponse: The Markdown file
        
    Raises:
        HTTPException: If file not found
    """
    try:
        logger.info(f"Download request for file_id: {file_id}")
        
        # Get file information
        file_service = FileService()
        file_info = await file_service.get_markdown_file_by_id(file_id)
        
        logger.info(f"File info retrieved: {file_info is not None}")
        
        if not file_info:
            logger.error(f"File not found: {file_id}")
            raise HTTPException(
                status_code=404,
                detail="File not found"
            )
        
        # Check if file exists
        file_path = PathLib(file_info.file_path)
        if not file_path.exists():
            raise HTTPException(
                status_code=404,
                detail="File not found on disk"
            )
        
        logger.info(f"File downloaded: {file_info.filename} (ID: {file_id})")
        
        return FileResponse(
            path=str(file_path),
            filename=file_info.filename,
            media_type="text/markdown"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error downloading file: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail="Internal server error during download"
        )
