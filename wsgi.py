"""
ToolVerse Platform - Production WSGI Entrypoint
Use with production WSGI application servers:
  Linux / Containers: gunicorn -w 4 -b 0.0.0.0:5000 wsgi:app
  Windows Server:    waitress-serve --port=5000 wsgi:app
"""
import os
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from backend.app import create_app
from backend.config.settings import ProductionConfig

# Strictly instantiated with ProductionConfig (DEBUG=False, SESSION_COOKIE_SECURE=True)
app = create_app(ProductionConfig)

if __name__ == "__main__":
    app.run()
