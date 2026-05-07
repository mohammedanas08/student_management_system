"""
run.py — Application entry point.

Usage:
    python run.py
"""

import os
from dotenv import load_dotenv

# Load .env before importing app (so config picks up env vars)
load_dotenv()

from app import create_app
from app.config.settings import get_config
from app.database.init_db import init_database
from app.utils.logger import setup_logging

config = get_config()

# Boot logging first so all subsequent messages are captured
setup_logging(level=config.LOG_LEVEL)

# Initialise MySQL database + tables
init_database(config)

# Create Flask app
app = create_app(config)

if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=config.DEBUG)
