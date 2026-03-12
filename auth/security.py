"""
auth/security.py
PIN hashing and verification using bcrypt.
"""

import bcrypt


def hash_pin(plain_pin: str) -> str:
    return bcrypt.hashpw(plain_pin.encode(), bcrypt.gensalt()).decode()


def verify_pin(plain_pin: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(plain_pin.encode(), hashed.encode())
    except Exception:
        return False
