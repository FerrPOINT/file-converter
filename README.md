# 📄 Document Converter

A modern web application for converting documents to Markdown format using FastAPI and Streamlit.

## 🚀 Features

- **FastAPI Backend**: RESTful API for document processing
- **Streamlit Frontend**: Modern web interface with drag & drop
- **Multiple Formats**: Support for PDF, DOC, DOCX, XLS, XLSX, PPT, PPTX, and more
- **Real-time Progress**: Progress bars and status updates
- **Automatic Documentation**: OpenAPI/Swagger docs included

## 🛠️ Technology Stack

- **Backend**: FastAPI, Python 3.8+
- **Frontend**: Streamlit
- **Document Processing**: Unstructured library
- **File Storage**: Local temporary storage
- **API Documentation**: FastAPI auto-generated docs

## 📋 Supported Formats

### Documents
- **Microsoft Office**: DOC, DOCX, XLS, XLSX, PPT, PPTX
- **Open Office**: ODT
- **PDF**: Portable Document Format
- **Text**: TXT, CSV, TSV, RTF

### Markup
- **Web**: HTML, XML
- **Documentation**: MD, RST, ORG

### Ebooks & Email
- **Ebooks**: EPUB
- **Email**: EML, MSG, P7S

### Images
- **Raster**: BMP, JPEG, PNG, TIFF, HEIC

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd file-converter
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**
   ```bash
   python run.py
   ```

4. **Access the application**
   - **Web Interface**: http://localhost:8501
   - **API Documentation**: http://localhost:8000/docs
   - **API Base URL**: http://localhost:8000

## 📖 Usage

### Web Interface (Streamlit)
1. Open http://localhost:8501 in your browser
2. Drag and drop a document or click to browse
3. Click "Convert to Markdown"
4. Download the converted file

### API Usage

#### Upload a file
```bash
curl -X POST "http://localhost:8000/api/v1/upload" \
     -H "Content-Type: multipart/form-data" \
     -F "file=@document.pdf"
```

#### Convert to Markdown
```bash
curl -X POST "http://localhost:8000/api/v1/convert" \
     -H "Content-Type: application/json" \
     -d '{"file_id": "your-file-id"}'
```

#### Download converted file
```bash
curl -X GET "http://localhost:8000/api/v1/download/your-markdown-file-id" \
     --output converted.md
```

## 🏗️ Project Structure

```
file-converter/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI application
│   ├── streamlit_app.py        # Streamlit web interface
│   ├── config.py              # Configuration settings
│   ├── models/                # Pydantic models
│   │   ├── upload.py
│   │   ├── conversion.py
│   │   └── download.py
│   ├── services/              # Business logic
│   │   ├── file_service.py
│   │   ├── conversion_service.py
│   │   └── validation_service.py
│   ├── api/                   # API endpoints
│   │   ├── upload.py
│   │   ├── conversion.py
│   │   └── download.py
│   └── utils/                 # Utilities
├── tests/                     # Test files
├── requirements.txt           # Python dependencies
├── run.py                     # Application launcher
└── README.md                  # This file
```

## 🔧 Configuration

Environment variables:
- `API_HOST`: FastAPI server host (default: localhost)
- `API_PORT`: FastAPI server port (default: 8000)
- `STREAMLIT_HOST`: Streamlit server host (default: localhost)
- `STREAMLIT_PORT`: Streamlit server port (default: 8501)
- `LOG_LEVEL`: Logging level (default: INFO)

## 🧪 Testing

Run tests:
```bash
pytest tests/
```

## 📝 API Documentation

The API documentation is automatically generated and available at:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🚀 Deployment

### Docker (Coming Soon)
```bash
docker build -t document-converter .
docker run -p 8000:8000 -p 8501:8501 document-converter
```

### Production Considerations
- Use a proper database for file metadata
- Implement file cleanup jobs
- Add authentication and authorization
- Use external file storage (S3, MinIO)
- Add rate limiting and monitoring

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License.

## 🆘 Support

For support and questions:
- Create an issue in the repository
- Check the API documentation at `/docs`
- Review the logs for error details

---

**Made with ❤️ using FastAPI and Streamlit**
