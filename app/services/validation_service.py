"""
File validation service.
"""
import logging
from pathlib import Path
from typing import Optional
from fastapi import UploadFile

from app.config import MAX_FILE_SIZE, SUPPORTED_EXTENSIONS

logger = logging.getLogger(__name__)

class ValidationResult:
    """Result of file validation."""
    def __init__(self, is_valid: bool, error_message: Optional[str] = None):
        self.is_valid = is_valid
        self.error_message = error_message

class ValidationService:
    """Service for validating uploaded files."""
    
    async def validate_file(self, file: UploadFile) -> ValidationResult:
        """
        Validate uploaded file.
        
        Args:
            file: The uploaded file
            
        Returns:
            ValidationResult: Validation result
        """
        try:
            # Check file size (file.size might be None)
            if file.size is not None and file.size > MAX_FILE_SIZE:
                return ValidationResult(
                    is_valid=False,
                    error_message=f"File size exceeds maximum allowed size of {MAX_FILE_SIZE} bytes"
                )
            
            # Check file extension
            file_extension = Path(file.filename).suffix.lower()
            if file_extension not in SUPPORTED_EXTENSIONS:
                return ValidationResult(
                    is_valid=False,
                    error_message=f"File type {file_extension} is not supported"
                )
            
            # Check if file has content (file.size might be None)
            if file.size is not None and file.size == 0:
                return ValidationResult(
                    is_valid=False,
                    error_message="File is empty"
                )
            
            logger.info(f"File validation passed: {file.filename}")
            return ValidationResult(is_valid=True)
            
        except Exception as e:
            logger.error(f"Error validating file: {str(e)}")
            return ValidationResult(
                is_valid=False,
                error_message="Error validating file"
            )
