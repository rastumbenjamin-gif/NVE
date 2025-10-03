import os

class Config:
    """Configuration settings for the NVE Hydro Plant Application"""
    
    # Flask settings
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    DEBUG = os.environ.get('FLASK_DEBUG', 'False').lower() == 'true'
    
    # NVE API settings
    NVE_API_KEY = os.environ.get('NVE_API_KEY')
    
    # Application settings
    FLASK_ENV = os.environ.get('FLASK_ENV', 'development')
    PORT = int(os.environ.get('PORT', 5001))
    
    # Data settings
    CACHE_TIMEOUT = int(os.environ.get('CACHE_TIMEOUT', 300))  # 5 minutes
    
    @staticmethod
    def init_app(app):
        pass

class DevelopmentConfig(Config):
    DEBUG = True
    NVE_API_KEY = "ol72Cs2TVUyZmrL6WRbW3Q=="  # Default dev key

class ProductionConfig(Config):
    DEBUG = False
    # Production API key should be set via environment variable
    NVE_API_KEY = os.environ.get('NVE_API_KEY')
    
    @classmethod
    def init_app(cls, app):
        if not cls.NVE_API_KEY:
            raise ValueError("NVE_API_KEY environment variable must be set in production")

config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
