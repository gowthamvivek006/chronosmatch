"""Convenience runner script for ChronosMatch server and dashboard."""
import os
import sys

# Add backend directory to Python path
backend_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "backend")
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

if __name__ == "__main__":
    import uvicorn
    print("\n" + "=" * 60)
    print("CHRONOSMATCH: ZERO-COPY HIGH-FREQUENCY TRADING ENGINE")
    print("=" * 60)
    print("-> Web Dashboard:  http://127.0.0.1:8000/dashboard")
    print("-> Swagger API:    http://127.0.0.1:8000/docs")
    print("-> Engine Health:  http://127.0.0.1:8000/health")
    print("=" * 60 + "\n")
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True, app_dir=backend_dir)
