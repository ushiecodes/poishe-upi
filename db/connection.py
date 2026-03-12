"""
db/connection.py
Singleton MySQL connection pool for Poishe UPI.
"""

import mysql.connector
from mysql.connector import pooling
from utils.config import DB_CONFIG


_pool: pooling.MySQLConnectionPool | None = None


def get_pool() -> pooling.MySQLConnectionPool:
    global _pool
    if _pool is None:
        _pool = pooling.MySQLConnectionPool(
            pool_name="poishe_pool",
            pool_size=5,
            **DB_CONFIG
        )
    return _pool


def get_connection() -> mysql.connector.MySQLConnection:
    return get_pool().get_connection()
