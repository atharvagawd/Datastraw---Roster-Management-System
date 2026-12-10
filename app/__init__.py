
from flask import Flask
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
import os

db = SQLAlchemy()


def create_app(test_config=None):
    app = Flask(__name__)

    # Database configuration
    database_url = os.getenv(
        'DATABASE_URL',
        'sqlite:///smart_roster.db'
    )

    # Convert Render PostgreSQL URL format if necessary
    if database_url.startswith('postgres://'):
        database_url = database_url.replace(
            'postgres://',
            'postgresql://',
            1
        )

    app.config.update(
        SQLALCHEMY_DATABASE_URI=database_url,
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        JSON_SORT_KEYS=False
    )

    # Apply test configuration if provided
    if test_config:
        app.config.update(test_config)

    # Enable CORS
    CORS(app)

    # Initialize database
    db.init_app(app)

    # Import models and routes
    from . import models
    from .routes import api

    # Register API blueprint
    app.register_blueprint(api, url_prefix='/api')

    # Create database tables if they don't exist
    with app.app_context():
        db.create_all()

    return app
