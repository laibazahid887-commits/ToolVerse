import os
import secrets
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent.parent
load_dotenv(BASE_DIR / ".env")


class Config:
    """Application configuration for ToolVerse platform."""
    SECRET_KEY = os.getenv("SECRET_KEY") or secrets.token_hex(32)
    DEBUG = os.getenv("FLASK_DEBUG", "1") == "1"
    PORT = int(os.getenv("PORT", 5000))
    HOST = os.getenv("HOST", "127.0.0.1")
    
    # Request & Upload Security (Accommodates heavy image & PDF tools up to 100MB)
    MAX_CONTENT_LENGTH = 100 * 1024 * 1024

    # Cookie & Session Security
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = os.getenv("SESSION_COOKIE_SECURE", "0") == "1"
    PERMANENT_SESSION_LIFETIME = 60 * 60 * 24 * 30  # 30 days
    
    # Platform Paths
    BASE_DIR = BASE_DIR
    TOOLS_DIR = BASE_DIR / "tools"
    
    # Database
    DATABASE_PATH = BASE_DIR / "backend" / "database" / "app.db"
    if not DATABASE_PATH.exists() and (BASE_DIR / "database" / "app.db").exists():
        DATABASE_PATH = BASE_DIR / "database" / "app.db"
        
    SCHEMA_PATH = BASE_DIR / "backend" / "database" / "schema.sql"
    if not SCHEMA_PATH.exists() and (BASE_DIR / "database" / "schema.sql").exists():
        SCHEMA_PATH = BASE_DIR / "database" / "schema.sql"
        
    # Frontend Paths
    FRONTEND_DIR = BASE_DIR / "frontend"
    TEMPLATE_FOLDER = str(FRONTEND_DIR)
    STATIC_FOLDER = str(FRONTEND_DIR / "static")
    
    # Metadata
    APP_NAME = "ToolVerse Platform"
    APP_VERSION = "3.0.0 (Modular Plugin Engine)"
    TOTAL_CATEGORIES = 8


class DevelopmentConfig(Config):
    DEBUG = True
    SESSION_COOKIE_SECURE = False
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"


class ProductionConfig(Config):
    DEBUG = False
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
