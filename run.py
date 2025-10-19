"""
Main entry point for running the Document Converter application.
"""
import subprocess
import sys
import time
import threading
import webbrowser
from pathlib import Path

def run_fastapi():
    """Run FastAPI server."""
    print("Starting FastAPI server...")
    subprocess.run([
        sys.executable, "-m", "uvicorn", 
        "app.main:app", 
        "--host", "localhost", 
        "--port", "8000", 
        "--reload"
    ])

def run_streamlit():
    """Run Streamlit server."""
    print("Starting Streamlit server...")
    subprocess.run([
        sys.executable, "-m", "streamlit", "run", 
        "app/streamlit_app.py",
        "--server.port", "8501",
        "--server.address", "localhost"
    ])

def main():
    """Main function to run both servers."""
    print("Document Converter - Starting servers...")
    print("=" * 50)
    
    # Start FastAPI in a separate thread
    fastapi_thread = threading.Thread(target=run_fastapi, daemon=True)
    fastapi_thread.start()
    
    # Wait a bit for FastAPI to start
    time.sleep(3)
    
    # Start Streamlit (this will block)
    run_streamlit()

if __name__ == "__main__":
    main()
