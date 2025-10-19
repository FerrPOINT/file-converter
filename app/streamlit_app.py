"""
Streamlit web interface for document conversion.
"""
import streamlit as st
import requests
import io
from pathlib import Path
import time

from app.config import API_URL, SUPPORTED_EXTENSIONS

# Page configuration
st.set_page_config(
    page_title="Document Converter",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        text-align: center;
        color: #1f77b4;
        margin-bottom: 2rem;
    }
    .success-message {
        background-color: #d4edda;
        color: #155724;
        padding: 1rem;
        border-radius: 0.5rem;
        border: 1px solid #c3e6cb;
    }
    .error-message {
        background-color: #f8d7da;
        color: #721c24;
        padding: 1rem;
        border-radius: 0.5rem;
        border: 1px solid #f5c6cb;
    }
</style>
""", unsafe_allow_html=True)

def main():
    """Main Streamlit application."""
    
    # Header
    st.markdown('<h1 class="main-header">📄 Document Converter</h1>', unsafe_allow_html=True)
    st.markdown("### Convert your documents to Markdown format")
    
    # Sidebar
    with st.sidebar:
        st.header("📋 Supported Formats")
        st.markdown("**Documents:** PDF, DOC, DOCX, XLS, XLSX, PPT, PPTX, ODT")
        st.markdown("**Text:** TXT, CSV, TSV, RTF, HTML, XML, MD, RST, ORG")
        st.markdown("**Ebooks:** EPUB, EML, MSG, P7S")
        st.markdown("**Images:** BMP, JPEG, PNG, TIFF, HEIC")
        
        st.header("ℹ️ How to use")
        st.markdown("1. Upload a document using drag & drop")
        st.markdown("2. Click 'Convert to Markdown'")
        st.markdown("3. Download the converted file")
        
        st.header("🔗 API Documentation")
        st.markdown(f"[FastAPI Docs]({API_URL}/docs)")
    
    # Main content
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.header("📤 Upload Document")
        
        # File uploader
        uploaded_file = st.file_uploader(
            "Choose a file to convert",
            type=list(SUPPORTED_EXTENSIONS),
            help="Drag and drop a file here or click to browse"
        )
        
        if uploaded_file:
            # Display file info
            st.success(f"✅ File uploaded: {uploaded_file.name}")
            st.info(f"📊 Size: {uploaded_file.size:,} bytes")
            
            # Convert button
            if st.button("🔄 Convert to Markdown", type="primary"):
                convert_document(uploaded_file)
    
    with col2:
        st.header("📊 Status")
        
        # API health check
        try:
            response = requests.get(f"{API_URL}/health", timeout=5)
            if response.status_code == 200:
                st.success("🟢 API is healthy")
            else:
                st.error("🔴 API is not responding")
        except requests.exceptions.RequestException:
            st.error("🔴 Cannot connect to API")
            st.info("Make sure FastAPI server is running on port 8000")

def convert_document(uploaded_file):
    """Convert uploaded document to Markdown."""
    
    # Show progress
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    try:
        # Step 1: Upload file
        status_text.text("📤 Uploading file...")
        progress_bar.progress(25)
        
        files = {"file": (uploaded_file.name, uploaded_file, uploaded_file.type)}
        upload_response = requests.post(f"{API_URL}/api/v1/upload", files=files, timeout=30)
        
        if upload_response.status_code != 200:
            st.error(f"❌ Upload failed: {upload_response.text}")
            return
        
        upload_data = upload_response.json()
        file_id = upload_data["file_id"]
        
        # Step 2: Convert file
        status_text.text("🔄 Converting to Markdown...")
        progress_bar.progress(50)
        
        convert_response = requests.post(
            f"{API_URL}/api/v1/convert",
            json={"file_id": file_id},
            timeout=60
        )
        
        if convert_response.status_code != 200:
            st.error(f"❌ Conversion failed: {convert_response.text}")
            return
        
        convert_data = convert_response.json()
        markdown_file_id = convert_data["markdown_file_id"]
        
        # Step 3: Download file
        status_text.text("📥 Preparing download...")
        progress_bar.progress(75)
        
        download_response = requests.get(f"{API_URL}/api/v1/download/{markdown_file_id}", timeout=30)
        
        if download_response.status_code != 200:
            st.error(f"❌ Download failed: {download_response.text}")
            return
        
        # Step 4: Complete
        progress_bar.progress(100)
        status_text.text("✅ Conversion complete!")
        
        # Show success message
        st.markdown('<div class="success-message">🎉 Document converted successfully!</div>', unsafe_allow_html=True)
        
        # Download button
        st.download_button(
            label="📥 Download Markdown File",
            data=download_response.content,
            file_name=f"{Path(uploaded_file.name).stem}.md",
            mime="text/markdown"
        )
        
        # Show conversion info
        st.info(f"⏱️ Processing time: {convert_data.get('processing_time', 'N/A')} seconds")
        
    except requests.exceptions.Timeout:
        st.error("⏰ Request timed out. Please try again.")
    except requests.exceptions.RequestException as e:
        st.error(f"❌ Error: {str(e)}")
    except Exception as e:
        st.error(f"❌ Unexpected error: {str(e)}")
    finally:
        # Clear progress
        time.sleep(1)
        progress_bar.empty()
        status_text.empty()

if __name__ == "__main__":
    main()
