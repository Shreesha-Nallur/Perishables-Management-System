import os
from dotenv import load_dotenv
from urllib.parse import quote_plus # Kept, though not strictly needed for the final URI here

load_dotenv()

class Config:
    """Application configuration class"""
    
    # --- Database Configuration ---
    # Prioritize 'DATABASE_URL' from .env file for security/flexibility.
    # Fallback is the hardcoded, unambiguous connection string you provided.
    # Note: The '#' in the password 'Legendary101#' must be URL-encoded as '%23'.
    # I've used the specific credentials from the first snippet ('pms_user') 
    # as the fallback, assuming they are the correct ones for your application.
    SQLALCHEMY_DATABASE_URI = os.getenv(
        'DATABASE_URL',
        'mysql+pymysql://pms_user:Legendary101%23@localhost/SE_DB'
    )
    
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # --- Security ---
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    
    # --- Session Configuration ---
    SESSION_COOKIE_SECURE = False  # Set to True in production with HTTPS
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    
    # --- Application Settings ---
    DEBUG = os.getenv('FLASK_ENV') == 'development'
    TESTING = False
    
    # --- Database Pool Settings ---
    SQLALCHEMY_ENGINE_OPTIONS = {
        'pool_size': 10,
        'pool_recycle': 3600,
        'pool_pre_ping': True
    }


class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    SQLALCHEMY_ECHO = True  # Log SQL queries
    
    # If the user's root:Legendary101%23@localhost/SE_DB was intended for development, 
    # it can be explicitly set here, but using the Config fallback is usually enough.


class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    SQLALCHEMY_ECHO = False
    SESSION_COOKIE_SECURE = True
    
    # In a real setup, DATABASE_URL MUST be set in the production environment.


class TestingConfig(Config):
    """Testing configuration"""
    TESTING = True
    # Use an in-memory SQLite database for fast, isolated tests
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:' 
    WTF_CSRF_ENABLED = False


# Configuration dictionary
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}
