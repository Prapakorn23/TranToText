"""Database connection configuration."""
import os
from flask import Flask
from .models import db


def init_db(app: Flask):
    """Initialize database connection."""
    # Database configuration
    # Support SQLite (default) or PostgreSQL/MySQL via environment variables
    database_url = os.environ.get('DATABASE_URL')
    
    if database_url:
        # Use external database (PostgreSQL, MySQL, etc.)
        app.config['SQLALCHEMY_DATABASE_URI'] = database_url
    else:
        # Use SQLite as default (for closed system)
        db_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'instance', 'pdf2text.db')
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'
    
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SQLALCHEMY_ECHO'] = os.environ.get('SQLALCHEMY_ECHO', 'False').lower() == 'true'
    
    # Initialize database
    db.init_app(app)
    
    # Create tables if they don't exist
    with app.app_context():
        db.create_all()
    
    return db

