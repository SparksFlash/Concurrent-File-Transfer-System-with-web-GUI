import os

class Config:
    HOST = 'localhost'
    PORT = 8888
    WEB_PORT = 5000
    

    BUFFER_SIZE = 1000 
    FLUSH_DELAY = 0.2   
    
    UPLOAD_FOLDER = 'uploads'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size

    SECRET_KEY = 'your-secret-key-here'
    SESSION_TYPE = 'filesystem'
    
    @classmethod
    def init_app(cls):
        """Initialize application directories"""
        if not os.path.exists(cls.UPLOAD_FOLDER):
            os.makedirs(cls.UPLOAD_FOLDER)