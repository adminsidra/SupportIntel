import subprocess
import os
import sys

def main():
    print("Starting FastAPI backend on port 8000...")
    print("Serving new web frontend at http://127.0.0.1:8000/")
    backend_process = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "api.main:app", "--host", "127.0.0.1", "--port", "8000"],
        cwd=os.path.dirname(os.path.abspath(__file__))
    )
    
    try:
        backend_process.wait()
    except KeyboardInterrupt:
        print("\nShutting down service...")
        backend_process.terminate()

if __name__ == "__main__":
    main()
