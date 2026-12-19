#!/usr/bin/env python3
"""
FastAPI Server Launcher
Run this script to start the French Tutor FastAPI server
"""

import subprocess
import sys
from pathlib import Path

def start_server():
    """Start the FastAPI server with uvicorn"""
    
    # Get the project root directory
    project_root = Path(__file__).parent
    
    # Path to the virtual environment Python executable
    venv_python = project_root / ".venv" / "Scripts" / "python.exe"
    
    # Check if virtual environment exists
    if not venv_python.exists():
        print("❌ Virtual environment not found!")
        print(f"Expected at: {venv_python}")
        print("\nPlease create a virtual environment first:")
        print("  python -m venv .venv")
        print("  .venv\\Scripts\\activate")
        print("  pip install -r requirements.txt")
        sys.exit(1)
    
    print("🚀 Starting FastAPI server...")
    print("📍 Server will be available at: http://localhost:8000")
    print("📚 API docs will be at: http://localhost:8000/docs")
    print("\n⌨️  Press CTRL+C to stop the server\n")
    
    try:
        # Start the uvicorn server
        subprocess.run(
            [
                str(venv_python),
                "-m",
                "uvicorn",
                "main:app",
                "--reload",
                "--port",
                "8000",
                "--host",
                "127.0.0.1"  # this PC only: the app has no login and uses a paid API key
            ],
            cwd=project_root,
            check=True
        )
    except KeyboardInterrupt:
        print("\n\n✅ Server stopped gracefully")
    except subprocess.CalledProcessError as e:
        print(f"\n❌ Error starting server: {e}")
        sys.exit(1)
    except FileNotFoundError:
        print("❌ Could not find uvicorn. Make sure it's installed:")
        print("  pip install uvicorn")
        sys.exit(1)

if __name__ == "__main__":
    start_server()
