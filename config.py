"""
Configuration settings for Smart Task Management System
Default: SQLite (zero setup). Set DATABASE_URL in .env for PostgreSQL.
"""

import os
from datetime import timedelta
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
SQLITE_PATH = os.path.join(BASE_DIR, 'smart_task.db')


class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'smart-task-mgmt-secret-key-2024')
    JWT_SECRET  = os.environ.get('JWT_SECRET',  'jwt-secret-2024')
    PERMANENT_SESSION_LIFETIME = timedelta(hours=24)

    # Use PostgreSQL if DATABASE_URL is explicitly set, otherwise SQLite
    _db_url = os.environ.get('DATABASE_URL', '').strip()
    SQLALCHEMY_DATABASE_URI = _db_url if _db_url else f'sqlite:///{SQLITE_PATH}'

    SQLALCHEMY_TRACK_MODIFICATIONS = False
