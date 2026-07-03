import subprocess
import sys
import time
import os

def start_services():
    print("====================================================================")
    print("🚀 Starting B2B SaaS Prospect Intelligence Platform...")
    print("====================================================================")
    
    # Ensure current directory is in python path
    env = os.environ.copy()
    env["PYTHONPATH"] = os.getcwd()

    # Start FastAPI Backend on port 8000
    backend_cmd = [sys.executable, "-m", "uvicorn", "backend.app.main:app", "--host", "127.0.0.1", "--port", "8000"]
    print(f"👉 Launching FastAPI Backend: {' '.join(backend_cmd)}")
    backend_proc = subprocess.Popen(
        backend_cmd,
        env=env,
        bufsize=1
    )
    
    # Wait for backend to start up
    time.sleep(3)
    
    # Start Streamlit Frontend
    frontend_cmd = [sys.executable, "-m", "streamlit", "run", "frontend/app.py"]
    print(f"👉 Launching Streamlit Frontend: {' '.join(frontend_cmd)}")
    frontend_proc = subprocess.Popen(
        frontend_cmd,
        env=env,
        bufsize=1
    )
    
    time.sleep(2)
    print("\n✅ Setup complete!")
    print("🌍 View Frontend Dashboard: http://localhost:8501")
    print("⚙️ View Backend API Docs:   http://localhost:8000/docs")
    print("\nPress Ctrl+C to terminate both servers.")
    print("--------------------------------------------------------------------\n")
    
    try:
        while True:
            # Check if processes are alive
            if backend_proc.poll() is not None:
                print("❌ FastAPI Backend crashed.")
                break
            if frontend_proc.poll() is not None:
                print("❌ Streamlit Frontend crashed.")
                break
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n🛑 Shutting down processes...")
    finally:
        backend_proc.terminate()
        frontend_proc.terminate()
        try:
            backend_proc.wait(timeout=3)
            frontend_proc.wait(timeout=3)
        except subprocess.TimeoutExpired:
            backend_proc.kill()
            frontend_proc.kill()
        print("👋 Services successfully stopped.")

if __name__ == "__main__":
    start_services()
