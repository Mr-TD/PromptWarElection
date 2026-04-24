"""
Application Configuration Classes
Separates Development, Testing, and Production settings.
"""

import os
from dotenv import load_dotenv

load_dotenv()


class BaseConfig:
    """Shared configuration across all environments."""
    SECRET_KEY: str = os.getenv('SECRET_KEY', 'dev-secret-change-in-prod')
    SQLALCHEMY_TRACK_MODIFICATIONS: bool = False
    JSON_SORT_KEYS: bool = False
    SESSION_COOKIE_HTTPONLY: bool = True
    SESSION_COOKIE_SAMESITE: str = 'Lax'

    # Google Services
    GOOGLE_MAPS_API_KEY: str = os.getenv('GOOGLE_MAPS_API_KEY', '')
    GOOGLE_TRANSLATE_ENABLED: bool = os.getenv('GOOGLE_TRANSLATE_ENABLED', 'true').lower() == 'true'
    GEMINI_API_KEY: str = os.getenv('GEMINI_API_KEY', '')
    GOOGLE_SHEETS_ID: str = os.getenv('GOOGLE_SHEETS_ID', '')


class DevelopmentConfig(BaseConfig):
    """Development environment."""
    DEBUG: bool = True
    SQLALCHEMY_DATABASE_URI: str = os.getenv('DATABASE_URL', 'sqlite:///election_assistant.db')


class TestingConfig(BaseConfig):
    """Testing environment — uses in-memory SQLite."""
    TESTING: bool = True
    SQLALCHEMY_DATABASE_URI: str = 'sqlite:///:memory:'
    WTF_CSRF_ENABLED: bool = False


class ProductionConfig(BaseConfig):
    """Production environment — enforce secure settings."""
    DEBUG: bool = False
    SQLALCHEMY_DATABASE_URI: str = os.getenv('DATABASE_URL', 'sqlite:///election_assistant.db')
    SESSION_COOKIE_SECURE: bool = True   # requires HTTPS


CONFIG_MAP = {
    'development': DevelopmentConfig,
    'testing': TestingConfig,
    'production': ProductionConfig,
}
