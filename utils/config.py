"""
utils/config.py
Central config. Edit DB_CONFIG to match your environment.
"""

import os

DB_CONFIG = {
    "host":     os.getenv("POISHE_DB_HOST",   "localhost"),
    "port":     int(os.getenv("POISHE_DB_PORT", 3306)),
    "user":     os.getenv("POISHE_DB_USER",   "root"),
    "password": os.getenv("POISHE_DB_PASS",   "admin"),
    "database": os.getenv("POISHE_DB_NAME",   "poishe_upi"),
}

APP_VERSION   = "1.0.0"
AUTHOR        = "Utkarsh Kamat and Mayank Gaunkar"
GITHUB        = "https://github.com/ushicodes/poishe-upi.git"
SERIAL_PORT   = os.getenv("POISHE_SERIAL_PORT", "/dev/ttyUSB0")  # Arduino serial port
SERIAL_BAUD   = int(os.getenv("POISHE_SERIAL_BAUD", 9600))
