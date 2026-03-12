"""
utils/config.py
Central config. All sensitive values must be set in .env
"""

import os

_db_pass = os.getenv("POISHE_DB_PASS")
if not _db_pass:
    raise EnvironmentError("POISHE_DB_PASS is not set. Add it to your .env file.")

DB_CONFIG = {
    "host":     os.getenv("POISHE_DB_HOST",   "localhost"),
    "port":     int(os.getenv("POISHE_DB_PORT", 3306)),
    "user":     os.getenv("POISHE_DB_USER",   "root"),
    "password": _db_pass,
    "database": os.getenv("POISHE_DB_NAME",   "poishe_upi"),
}

APP_VERSION = "1.0.0"
AUTHOR      = "Utkarsh Kamat and Mayank Gaonkar"
GITHUB      = "https://github.com/ushiecodes/poishe-upi.git"
SERIAL_PORT = os.getenv("POISHE_SERIAL_PORT", "COM3")
SERIAL_BAUD = int(os.getenv("POISHE_SERIAL_BAUD", 9600))
