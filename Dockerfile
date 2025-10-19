# Use Python 3.11 slim image
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies including Pandoc and textract dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    libmagic1 \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libgomp1 \
    libgthread-2.0-0 \
    libffi-dev \
    shared-mime-info \
    libgl1-mesa-dev \
    libgl1-mesa-dri \
    libx11-6 \
    libxrender1 \
    # Pandoc and LaTeX support
    pandoc \
    texlive-latex-base \
    texlive-latex-extra \
    texlive-fonts-recommended \
           # Textract dependencies
           antiword \
           unrtf \
           poppler-utils \
           # OCR dependencies
           tesseract-ocr \
           tesseract-ocr-rus \
           tesseract-ocr-eng \
    # Additional text processing tools
    catdoc \
    # Image processing
    libjpeg-dev \
    libpng-dev \
    libtiff-dev \
    libfreetype6-dev \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create necessary directories
RUN mkdir -p uploads converted

# Expose ports
EXPOSE 8000 8501

# Set environment variables for non-standard ports
ENV API_PORT=8000
ENV STREAMLIT_PORT=8501

# Create startup script
RUN echo '#!/bin/bash\n\
echo "Starting FastAPI server on port $API_PORT..."\n\
python -m uvicorn app.main:app --host 0.0.0.0 --port $API_PORT &\n\
echo "Waiting for FastAPI to start..."\n\
sleep 5\n\
echo "Starting Streamlit server on port $STREAMLIT_PORT..."\n\
python -m streamlit run app/streamlit_app.py --server.port $STREAMLIT_PORT --server.address 0.0.0.0\n\
' > start.sh && chmod +x start.sh

# Start the application
CMD ["./start.sh"]
