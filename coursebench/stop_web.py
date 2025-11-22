#!/usr/bin/env python3
"""
Stop CourseBench Web Server

Finds and stops the running web server process.
"""

import subprocess
import sys
import signal
import os

def stop_web_server():
    """Stop the running web server."""
    print("🛑 Stopping CourseBench Web Server...")
    
    try:
        # Find the process running on port 8000
        result = subprocess.run(['lsof', '-ti:8000'], capture_output=True, text=True)
        
        if result.returncode == 0 and result.stdout.strip():
            pid = result.stdout.strip()
            print(f"📡 Found server process: {pid}")
            
            # Kill the process
            os.kill(int(pid), signal.SIGTERM)
            print("✅ Web server stopped successfully")
        else:
            print("ℹ️  No web server found running on port 8000")
            
    except Exception as e:
        print(f"❌ Error stopping server: {e}")
        print("   You may need to stop it manually or restart your terminal")

if __name__ == "__main__":
    stop_web_server()
