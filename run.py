import os
import sys
from pathlib import Path

# Add project root to sys.path
ROOT_DIR = Path(__file__).resolve().parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

try:
    from backend.app import create_app
    from backend.config.settings import Config, ProductionConfig, DevelopmentConfig
except ImportError:
    from app.main import create_app
    from config.settings import Config, ProductionConfig, DevelopmentConfig

# Automatically select configuration based on environment
flask_env = os.environ.get("FLASK_ENV", "development")
flask_debug = os.environ.get("FLASK_DEBUG", "1") == "1"

if flask_env == "production" or not flask_debug:
    selected_config = ProductionConfig
else:
    selected_config = DevelopmentConfig

app = create_app(selected_config)

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    host = os.environ.get("HOST", "127.0.0.1")
    debug = selected_config.DEBUG
    
    print(f">> ToolVerse Platform running at http://{host}:{port} [{selected_config.__name__}, Debug: {debug}]")
    app.run(host=host, port=port, debug=debug)
