"""
db_connect.py - KhpalRide Database Connection Layer
====================================================
Provides a single reusable pyodbc connection factory that reads
settings from config.py and prevents hanging transactions.
"""

import pyodbc
from config import DB_CONFIG


def build_connection_string() -> str:
    """Constructs the ODBC connection string from config.py settings."""
    driver   = DB_CONFIG.get("driver", "ODBC Driver 17 for SQL Server")
    server   = DB_CONFIG.get("server", "localhost")
    database = DB_CONFIG.get("database", "KhpalRideDB")
    trusted  = DB_CONFIG.get("trusted", True)

    if trusted:
        return (
            f"DRIVER={{{driver}}};"
            f"SERVER={server};"
            f"DATABASE={database};"
            f"Trusted_Connection=yes;"
        )
    else:
        user     = DB_CONFIG.get("user", "")
        password = DB_CONFIG.get("password", "")
        return (
            f"DRIVER={{{driver}}};"
            f"SERVER={server};"
            f"DATABASE={database};"
            f"UID={user};"
            f"PWD={password};"
        )


def get_connection() -> pyodbc.Connection:
    """
    Opens and returns a live pyodbc connection to KhpalRideDB.

    Raises:
        ConnectionError: If the connection cannot be established.
    Returns:
        pyodbc.Connection: An active database connection.
    """
    try:
        conn = pyodbc.connect(build_connection_string(), timeout=10)
        conn.autocommit = True
        return conn
    except pyodbc.Error as exc:
        raise ConnectionError(
            f"Database Connection Failure.\n"
            f"Verify config.py credentials and ensure SQL Server is running.\n"
            f"Detail: {exc}"
        ) from exc
