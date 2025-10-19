"""
FastAPI application for document conversion.
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
import uvicorn
import os
from pathlib import Path

from app.config import API_HOST, API_PORT, UPLOAD_DIR, CONVERTED_DIR
from app.api import upload, conversion, download

# Create FastAPI app
app = FastAPI(
    title="Document Converter API",
    description="API for converting documents to Markdown format",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(upload.router, prefix="/api/v1", tags=["upload"])
app.include_router(conversion.router, prefix="/api/v1", tags=["conversion"])
app.include_router(download.router, prefix="/api/v1", tags=["download"])

@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "message": "Document Converter API",
        "version": "1.0.0",
        "docs": "/docs",
        "streamlit_ui": f"http://localhost:8501"
    }

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "timestamp": "2025-01-15T15:30:00Z",
        "version": "1.0.0"
    }

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host=API_HOST,
        port=API_PORT,
        reload=True
    )
