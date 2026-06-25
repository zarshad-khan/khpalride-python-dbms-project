"""
config.py - KhpalRide Application Configuration
===============================================
Central configuration module. Edit this file to match your local
SQL Server setup before running the application.
"""

# ── Database Connection ──────────────────────────────────────────────────────
DB_CONFIG = {
    "driver":   "ODBC Driver 17 for SQL Server",
    "server":   "localhost",          # Change to ".\\SQLEXPRESS" for Express edition
    "database": "KhpalRideDB",
    "trusted":  True,                 # True = Windows Authentication
    "user":     "",                   # Only used when trusted = False
    "password": "",                   # Only used when trusted = False
}

# ── Application Settings ─────────────────────────────────────────────────────
APP_TITLE   = "KhpalRide – Smart Carpooling Platform"
APP_WIDTH   = 1100
APP_HEIGHT  = 680
THEME       = "Dark"
COLOR_THEME = "blue"

# ── Fare Defaults ────────────────────────────────────────────────────────────
DEFAULT_WALLET_BALANCE = 5000.00
BASE_FARE_PKR          = 150
FARE_PER_KM_PKR        = 45
