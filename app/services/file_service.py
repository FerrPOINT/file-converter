"""
File management service.
"""
import json
import uuid
import os
import logging
from pathlib import Path
from datetime import datetime
from typing import Optional
from uuid import UUID
from fastapi import UploadFile

from app.config import UPLOAD_DIR, CONVERTED_DIR
from app.models.upload import FileInfo
from app.models.download import MarkdownFileInfo

logger = logging.getLogger(__name__)

class FileService:
    """Service for managing files."""
    
    def __init__(self):
        self.uploads_dir = UPLOAD_DIR
        self.converted_dir = CONVERTED_DIR
        # In-memory storage for demo (in production, use database)
        self.file_metadata = {}
        self.markdown_metadata = {}
    
    async def save_uploaded_file(self, file: UploadFile) -> FileInfo:
        """
        Save uploaded file to disk.
        
        Args:
            file: The uploaded file
            
        Returns:
            FileInfo: Information about the saved file
        """
        try:
            logger.info(f"Starting file upload for: {file.filename}")
            logger.info(f"Upload directory: {self.uploads_dir}")
            logger.info(f"Upload directory exists: {self.uploads_dir.exists()}")
            
            # Generate unique file ID
            file_id = uuid.uuid4()
            
            # Create filename with ID
            file_extension = Path(file.filename).suffix
            filename = f"{file_id}{file_extension}"
            file_path = self.uploads_dir / filename
            
            # Save file to disk
            with open(file_path, "wb") as buffer:
                content = await file.read()
                buffer.write(content)
            
            # Create file info
            file_info = FileInfo(
                file_id=file_id,
                filename=file.filename,
                size=file.size,
                file_path=str(file_path),
                content_type=file.content_type or "application/octet-stream",
                uploaded_at=datetime.now()
            )
            
            # Store metadata in memory
            self.file_metadata[str(file_id)] = file_info
            
            # Store metadata in file
            metadata_file = self.uploads_dir / f"{file_id}.meta"
            with open(metadata_file, "w") as f:
                json.dump({
                    "filename": file.filename,
                    "content_type": file.content_type or "application/octet-stream",
                    "size": file.size,
                    "uploaded_at": file_info.uploaded_at.isoformat()
                }, f)
            
            logger.info(f"File saved: {file.filename} -> {file_path}")
            return file_info
            
        except Exception as e:
            logger.error(f"Error saving file: {str(e)}")
            raise
    
    async def get_file_by_id(self, file_id: str) -> Optional[FileInfo]:
        """
        Get file information by ID.
        
        Args:
            file_id: The file ID
            
        Returns:
            FileInfo: File information or None if not found
        """
        logger.info(f"Looking for file_id: {file_id}")
        
        # First try to get from memory
        if file_id in self.file_metadata:
            return self.file_metadata[file_id]
        
        # If not in memory, try to reconstruct from file system
        try:
            # Look for files with this ID (excluding .meta files)
            for file_path in self.uploads_dir.glob(f"{file_id}.*"):
                if file_path.exists() and not file_path.name.endswith('.meta'):
                    stat = file_path.stat()
                    
                    # Try to get original filename from metadata file
                    metadata_file = self.uploads_dir / f"{file_id}.meta"
                    filename = f"file_{str(file_id)[:8]}.txt"
                    content_type = "text/plain"
                    
                    if metadata_file.exists():
                        try:
                            with open(metadata_file, "r") as f:
                                metadata = json.load(f)
                                filename = metadata.get("filename", filename)
                                content_type = metadata.get("content_type", content_type)
                        except:
                            pass
                    
                    file_info = FileInfo(
                        file_id=UUID(file_id),
                        filename=filename,
                        size=stat.st_size,
                        file_path=str(file_path),
                        content_type=content_type,
                        uploaded_at=datetime.fromtimestamp(stat.st_mtime)
                    )
                    
                    # Cache in memory
                    self.file_metadata[file_id] = file_info
                    logger.info(f"Reconstructed file info for {file_id}")
                    return file_info
                    
        except Exception as e:
            logger.error(f"Error reconstructing file info for {file_id}: {e}")
        
        logger.info(f"File not found: {file_id}")
        return None
    
    async def save_markdown_file(self, content: str, original_filename: str) -> MarkdownFileInfo:
        """
        Save converted Markdown file.
        
        Args:
            content: Markdown content
            original_filename: Original filename
            
        Returns:
            MarkdownFileInfo: Information about the saved Markdown file
        """
        try:
            # Generate unique file ID
            file_id = uuid.uuid4()
            
            # Create filename
            filename = f"{Path(original_filename).stem}.md"
            file_path = self.converted_dir / f"{file_id}.md"
            
            # Save file to disk
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(content)
            
            # Create file info
            file_info = MarkdownFileInfo(
                file_id=file_id,
                filename=filename,
                original_filename=original_filename,
                file_path=str(file_path),
                size=len(content.encode("utf-8")),
                converted_at=datetime.now()
            )
            
            # Store metadata in memory
            self.markdown_metadata[str(file_id)] = file_info
            
            # Store metadata in file
            metadata_file = self.converted_dir / f"{file_id}.meta"
            with open(metadata_file, "w") as f:
                json.dump({
                    "filename": file_info.filename,
                    "original_filename": file_info.original_filename,
                    "size": file_info.size,
                    "converted_at": file_info.converted_at.isoformat()
                }, f)
            
            logger.info(f"Markdown file saved: {filename} -> {file_path}")
            return file_info
            
        except Exception as e:
            logger.error(f"Error saving Markdown file: {str(e)}")
            raise
    
    async def get_markdown_file_by_id(self, file_id: str) -> Optional[MarkdownFileInfo]:
        """
        Get Markdown file information by ID.
        
        Args:
            file_id: The file ID
            
        Returns:
            MarkdownFileInfo: File information or None if not found
        """
        # First try to get from memory
        if file_id in self.markdown_metadata:
            return self.markdown_metadata[file_id]
        
        # If not in memory, try to reconstruct from file system
        try:
            # Look for markdown files with this ID
            for file_path in self.converted_dir.glob(f"{file_id}.*"):
                if file_path.exists() and not file_path.name.endswith('.meta'):
                    stat = file_path.stat()
                    
                    # Try to get original filename from metadata file
                    metadata_file = self.converted_dir / f"{file_id}.meta"
                    filename = f"converted_{str(file_id)[:8]}.md"
                    original_filename = filename
                    
                    converted_at = datetime.fromtimestamp(stat.st_mtime)
                    
                    if metadata_file.exists():
                        try:
                            with open(metadata_file, "r") as f:
                                metadata = json.load(f)
                                filename = metadata.get("filename", filename)
                                original_filename = metadata.get("original_filename", original_filename)
                                converted_at_str = metadata.get("converted_at")
                                if converted_at_str:
                                    converted_at = datetime.fromisoformat(converted_at_str)
                        except:
                            pass
                    
                    file_info = MarkdownFileInfo(
                        file_id=UUID(file_id),
                        filename=filename,
                        original_filename=original_filename,
                        size=stat.st_size,
                        file_path=str(file_path),
                        converted_at=converted_at
                    )
                    
                    # Cache in memory
                    self.markdown_metadata[file_id] = file_info
                    logger.info(f"Reconstructed markdown file info for {file_id}")
                    return file_info
                    
        except Exception as e:
            logger.error(f"Error reconstructing markdown file info for {file_id}: {e}")
        
        logger.info(f"Markdown file not found: {file_id}")
        return None
