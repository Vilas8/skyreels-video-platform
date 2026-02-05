import os
from datetime import timedelta
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Flask
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    
    # JWT
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'jwt-secret-key-change-in-production')
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=24)
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(days=30)
    
    # Supabase
    SUPABASE_URL = os.getenv('SUPABASE_URL')
    SUPABASE_KEY = os.getenv('SUPABASE_KEY')
    
    # API Configuration
    APIFREE_API_KEY = os.getenv('APIFREE_API_KEY')
    APIFREE_API_URL = os.getenv('APIFREE_API_URL', 'https://api.apifree.ai/v1/skyreels')
    
    # Application Settings
    MAX_VIDEO_DURATION = int(os.getenv('MAX_VIDEO_DURATION', 60))
    MAX_VIDEOS_PER_USER = int(os.getenv('MAX_VIDEOS_PER_USER', 100))
    UPLOAD_FOLDER = os.getenv('UPLOAD_FOLDER', 'uploads')
    GENERATED_VIDEOS_FOLDER = os.getenv('GENERATED_VIDEOS_FOLDER', 'generated_videos')
    MAX_CONTENT_LENGTH = 50 * 1024 * 1024  # 50MB max file size
    
    # Default credits for new users
    DEFAULT_USER_CREDITS = 100
