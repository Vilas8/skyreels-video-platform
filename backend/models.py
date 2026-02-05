from datetime import datetime
from typing import Optional, Dict, Any
import uuid

class User:
    """User model"""
    def __init__(self, id: str, email: str, username: str, password_hash: str,
                 api_key: Optional[str] = None, credits: int = 100,
                 created_at: datetime = None, updated_at: datetime = None):
        self.id = id
        self.email = email
        self.username = username
        self.password_hash = password_hash
        self.api_key = api_key
        self.credits = credits
        self.created_at = created_at or datetime.now()
        self.updated_at = updated_at or datetime.now()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert user to dictionary (exclude password)"""
        return {
            'id': self.id,
            'email': self.email,
            'username': self.username,
            'api_key': self.api_key,
            'credits': self.credits,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

class Video:
    """Video model"""
    def __init__(self, id: str, user_id: str, title: str, prompt: str,
                 model_id: str, resolution: str, num_frames: int,
                 status: str = 'pending', video_url: Optional[str] = None,
                 thumbnail_url: Optional[str] = None, duration: Optional[int] = None,
                 created_at: datetime = None, completed_at: Optional[datetime] = None):
        self.id = id
        self.user_id = user_id
        self.title = title
        self.prompt = prompt
        self.model_id = model_id
        self.resolution = resolution
        self.num_frames = num_frames
        self.status = status
        self.video_url = video_url
        self.thumbnail_url = thumbnail_url
        self.duration = duration
        self.created_at = created_at or datetime.now()
        self.completed_at = completed_at
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert video to dictionary"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'title': self.title,
            'prompt': self.prompt,
            'model_id': self.model_id,
            'resolution': self.resolution,
            'num_frames': self.num_frames,
            'status': self.status,
            'video_url': self.video_url,
            'thumbnail_url': self.thumbnail_url,
            'duration': self.duration,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None
        }
