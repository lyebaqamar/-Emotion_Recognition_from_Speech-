"""
VOXANALYTICA Configuration Module

Manages application configuration for different environments
(development, testing, production).
"""

import os
from typing import Dict, Any


class Config:
    """Base configuration class with common settings."""
    
    # Flask Configuration
    FLASK_ENV = os.getenv('FLASK_ENV', 'development')
    DEBUG = os.getenv('DEBUG', 'False') == 'True'
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    
    # Server Configuration
    HOST = os.getenv('HOST', '0.0.0.0')
    PORT = int(os.getenv('PORT', 7860))
    
    # Audio Configuration
    AUDIO_SAMPLE_RATE = 22050
    AUDIO_DURATION = 2.5
    AUDIO_MFCC_COEFFICIENTS = 30
    
    # Model Configuration
    MODEL_PATH = os.getenv('MODEL_PATH', None)
    
    # Upload Configuration
    UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'static', 'uploads')
    MAX_CONTENT_LENGTH = 50 * 1024 * 1024  # 50MB
    ALLOWED_AUDIO_EXTENSIONS = {'.wav', '.mp3', '.flac', '.ogg', '.m4a', '.aac'}
    
    # Logging Configuration
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    LOG_FILE = os.getenv('LOG_FILE', 'app.log')
    
    # API Configuration
    JSON_SORT_KEYS = False
    JSONIFY_PRETTYPRINT_REGULAR = False
    
    # Emotion Classes (8 emotions)
    EMOTION_CLASSES = [
        'Neutral', 'Calm', 'Happy', 'Sad', 
        'Angry', 'Fearful', 'Disgust', 'Surprised'
    ]


class DevelopmentConfig(Config):
    """Development environment configuration."""
    
    DEBUG = True
    FLASK_ENV = 'development'
    LOG_LEVEL = 'DEBUG'


class ProductionConfig(Config):
    """Production environment configuration."""
    
    DEBUG = False
    FLASK_ENV = 'production'
    LOG_LEVEL = 'INFO'
    SECRET_KEY = os.getenv('SECRET_KEY', 'production-secret-key-required')
    
    # Enhanced security for production
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'


class TestingConfig(Config):
    """Testing environment configuration."""
    
    DEBUG = True
    TESTING = True
    LOG_LEVEL = 'DEBUG'


# Configuration dictionary
config_dict: Dict[str, Any] = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}


def get_config(config_name: str = None) -> Config:
    """
    Get configuration object for the specified environment.
    
    Args:
        config_name: Name of the environment (development, production, testing)
                    If None, uses FLASK_ENV environment variable
    
    Returns:
        Configuration class instance
    """
    if config_name is None:
        config_name = os.getenv('FLASK_ENV', 'development')
    
    return config_dict.get(config_name, config_dict['default'])
