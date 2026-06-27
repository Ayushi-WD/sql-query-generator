"""
Core module for application
"""
from app.core.config import settings
from app.core.database import engine, SessionLocal, Base, get_db, create_tables