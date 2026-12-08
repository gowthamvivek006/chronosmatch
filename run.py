"""Convenience and production runner script for ChronosMatch server and dashboard."""
import os
import sys

# Add backend directory to Python path
backend_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "backend")
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

if __name__ == "__main__":
    import uvicorn

    is_cloud = "PORT" in os.environ or os.environ.get("ENV", "").lower() == "production"
    port = int(os.environ.get("PORT", 8000))
    host = os.environ.get("HOST", "0.0.0.0" if is_cloud else "127.0.0.1")
    reload_enabled = not is_cloud

    print("\n" + "=" * 60)
    print("CHRONOSMATCH: ZERO-COPY HIGH-FREQUENCY TRADING ENGINE")
    print("=" * 60)
    print(f"-> Mode:           {'PRODUCTION' if is_cloud else 'LOCAL DEVELOPMENT'}")
    print(f"-> Listening on:   http://{host}:{port}")
    print(f"-> Web Dashboard:  http://{host}:{port}/dashboard")
    print(f"-> Swagger API:    http://{host}:{port}/docs")
    print(f"-> Engine Health:  http://{host}:{port}/health")
    print("=" * 60 + "\n")
    uvicorn.run("main:app", host=host, port=port, reload=reload_enabled, app_dir=backend_dir)
