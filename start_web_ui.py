#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Start ComicMotion Web UI
"""

import os
import sys
import subprocess
import time
from pathlib import Path

def check_dependencies():
    """Check if required dependencies are installed"""
    required_packages = ['flask', 'flask-cors', 'requests']
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print("❌ Missing required packages:")
        for package in missing_packages:
            print(f"   - {package}")
        print(f"\n💡 Install them with:")
        print(f"   pip install {' '.join(missing_packages)}")
        return False
    
    return True

def check_comic_motion_api():
    """Check if ComicMotion API is running"""
    import requests
    
    try:
        response = requests.get('http://localhost:8080/health', timeout=5)
        return True
    except:
        try:
            # Try a simple test request
            response = requests.post('http://localhost:8080/invocations', 
                                   json={'prompt': 'test'}, 
                                   timeout=5)
            return True
        except:
            return False

def start_web_ui():
    """Start the web UI server"""
    print("🌐 ComicMotion Web UI Startup")
    print("=" * 40)
    
    # Check dependencies
    print("🔍 Checking dependencies...")
    if not check_dependencies():
        return False
    
    print("✅ Dependencies OK")
    
    # Check ComicMotion API
    print("🔍 Checking ComicMotion API...")
    if check_comic_motion_api():
        print("✅ ComicMotion API is running")
    else:
        print("⚠️ ComicMotion API not detected at localhost:8080")
        print("   Make sure to start the ComicMotion agent first:")
        print("   python comic_motion_strands_agent.py")
        
        response = input("\n   Continue anyway? (y/N): ")
        if response.lower() != 'y':
            return False
    
    # Create necessary directories
    print("📁 Setting up directories...")
    directories = ['input', 'videos', 'comic_projects']
    for dir_name in directories:
        Path(dir_name).mkdir(exist_ok=True)
        print(f"   ✅ {dir_name}/")
    
    # Start the web server
    print("\n🚀 Starting Web UI Server...")
    print("   URL: http://localhost:5000")
    print("   Press Ctrl+C to stop")
    print("-" * 40)
    
    try:
        # Change to web_ui directory and start server
        os.chdir('web_ui')
        subprocess.run([sys.executable, 'server.py'])
    except KeyboardInterrupt:
        print("\n\n👋 Web UI Server stopped")
    except Exception as e:
        print(f"\n❌ Error starting server: {e}")
        return False
    
    return True

if __name__ == "__main__":
    success = start_web_ui()
    if not success:
        sys.exit(1)