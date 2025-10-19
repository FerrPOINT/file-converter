"""
Document conversion API endpoints.
"""
from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse
import logging
import time

from app.models.conversion import ConversionRequest, ConversionResponse
from app.services.iron_conversion_service import IronConversionService
from app.services.file_service import FileService

router = APIRouter()
logger = logging.getLogger(__name__)

@router.post("/convert", response_model=ConversionResponse)
async def convert_document(request: ConversionRequest):
    """
    Convert an uploaded file to Markdown using Iron Technologies.
    
    Uses specialized industrial-grade libraries for maximum quality conversion:
    - pdfplumber for PDF documents
    - python-docx for DOCX documents  
    - pandas + openpyxl for Excel documents
    - python-pptx for PowerPoint documents
    - Pandoc for universal conversion (RTF, ODT, EPUB, LaTeX, etc.)
    - BeautifulSoup for HTML documents
    - Textract as fallback for complex cases
    
    Full Russian language support and structure preservation.
    
    Args:
        request: Conversion request with file_id
        
    Returns:
        ConversionResponse: Information about the conversion
        
    Raises:
        HTTPException: If conversion fails
    """
    try:
        start_time = time.time()
        
        # Get file information
        file_service = FileService()
        file_info = await file_service.get_file_by_id(str(request.file_id))
        
        logger.info(f"Looking for file_id: {request.file_id}")
        logger.info(f"File found: {file_info is not None}")
        
        if not file_info:
            raise HTTPException(
                status_code=404,
                detail="File not found"
            )
        
        # Convert file using Iron Technologies
        conversion_service = IronConversionService()
        conversion_result = await conversion_service.convert_to_markdown(str(request.file_id))
        
        if not conversion_result.success:
            raise HTTPException(
                status_code=500,
                detail=f"Conversion failed: {conversion_result.error_message}"
            )
        
        processing_time = time.time() - start_time
        
        logger.info(f"File converted successfully: {file_info.filename} (ID: {request.file_id})")
        
        return ConversionResponse(
            file_id=request.file_id,
            conversion_status="success",
            markdown_file_id=conversion_result.markdown_file_id,
            processing_time=processing_time
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error converting file: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail="Internal server error during conversion"
        )
