"""Production entry point using Waitress (Windows Server LAN deployment)."""
import os

from waitress import serve

from config.wsgi import application

if __name__ == "__main__":
    host = os.environ.get("EAIMS_HOST", "0.0.0.0")
    port = int(os.environ.get("EAIMS_PORT", "8000"))
    threads = int(os.environ.get("EAIMS_THREADS", "8"))
    print(f"BHUMI EAIMS - Waitress serving on http://{host}:{port} (threads={threads})")
    serve(application, host=host, port=port, threads=threads)
