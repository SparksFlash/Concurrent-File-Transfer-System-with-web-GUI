import os

class Config:
    # Server Configuration
    HOST = 'localhost'
    PORT = 8888
    WEB_PORT = 5000
    
    # File Transfer Settings
    BUFFER_SIZE = 1000  # Max 1000 bytes per flush
    FLUSH_DELAY = 0.2   # 200 milliseconds sleep
    
    # File Directory
    UPLOAD_FOLDER = 'uploads'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size
    
    # Web Interface
    SECRET_KEY = 'your-secret-key-here'
    SESSION_TYPE = 'filesystem'
    
    @classmethod
    def init_app(cls):
        """Initialize application directories"""
        if not os.path.exists(cls.UPLOAD_FOLDER):
            os.makedirs(cls.UPLOAD_FOLDER)