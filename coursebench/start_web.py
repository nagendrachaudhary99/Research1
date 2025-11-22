#!/usr/bin/env python3
"""
CourseBench Web UI Startup Script

Starts the FastAPI web application for CourseBench.
"""

import uvicorn
import sys
from pathlib import Path

# Add web directory to path
sys.path.append(str(Path(__file__).parent / "web"))

if __name__ == "__main__":
    print("🚀 Starting CourseBench Web UI...")
    print("📊 Memory in Small AI Agents for Course Planning")
    print("🌐 Web interface will be available at: http://localhost:8000")
    print("📁 Upload your course catalogs and student profiles")
    print("🧪 Test different memory backends interactively")
    print("📈 View comprehensive results and visualizations")
    print("\n" + "="*60)
    
    uvicorn.run(
        "web.app:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
