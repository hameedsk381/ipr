#!/usr/bin/env python3
"""
Startup script for the WhatsApp Chat to Press Notes Generator
"""

import uvicorn
from app import app
from config import API_TITLE, API_VERSION

if __name__ == "__main__":
    print(f"🚀 Starting {API_TITLE} v{API_VERSION}")
    print("📝 API Documentation: http://localhost:8000/docs")
    print("🌐 Web Interface: http://localhost:8000")
    print("🔍 Health Check: http://localhost:8000/health")
    print("\nPress Ctrl+C to stop the server")
    
    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    ) 