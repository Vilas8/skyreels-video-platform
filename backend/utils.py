from supabase import create_client, Client
from config import Config
import bcrypt
import requests
import uuid
from datetime import datetime
from typing import Optional, Dict, Any

# Initialize Supabase client
supabase: Client = create_client(Config.SUPABASE_URL, Config.SUPABASE_KEY)

def hash_password(password: str) -> str:
    """Hash a password using bcrypt"""
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def verify_password(password: str, password_hash: str) -> bool:
    """Verify a password against its hash"""
    return bcrypt.checkpw(password.encode('utf-8'), password_hash.encode('utf-8'))

def get_user_by_email(email: str) -> Optional[Dict[str, Any]]:
    """Get user by email from database"""
    try:
        response = supabase.table('users').select('*').eq('email', email).execute()
        return response.data[0] if response.data else None
    except Exception as e:
        print(f"Error getting user by email: {e}")
        return None

def get_user_by_id(user_id: str) -> Optional[Dict[str, Any]]:
    """Get user by ID from database"""
    try:
        response = supabase.table('users').select('*').eq('id', user_id).execute()
        return response.data[0] if response.data else None
    except Exception as e:
        print(f"Error getting user by ID: {e}")
        return None

def create_user(email: str, username: str, password: str) -> Optional[Dict[str, Any]]:
    """Create a new user"""
    try:
        password_hash = hash_password(password)
        user_data = {
            'email': email,
            'username': username,
            'password_hash': password_hash,
            'credits': Config.DEFAULT_USER_CREDITS,
            'created_at': datetime.now().isoformat(),
            'updated_at': datetime.now().isoformat()
        }
        response = supabase.table('users').insert(user_data).execute()
        return response.data[0] if response.data else None
    except Exception as e:
        print(f"Error creating user: {e}")
        return None

def update_user_credits(user_id: str, credits: int) -> bool:
    """Update user credits"""
    try:
        supabase.table('users').update({'credits': credits, 'updated_at': datetime.now().isoformat()}).eq('id', user_id).execute()
        return True
    except Exception as e:
        print(f"Error updating user credits: {e}")
        return False

def create_video_record(user_id: str, title: str, prompt: str, model_id: str,
                       resolution: str, num_frames: int) -> Optional[Dict[str, Any]]:
    """Create a video record in database"""
    try:
        video_data = {
            'user_id': user_id,
            'title': title,
            'prompt': prompt,
            'model_id': model_id,
            'resolution': resolution,
            'num_frames': num_frames,
            'status': 'pending',
            'created_at': datetime.now().isoformat()
        }
        response = supabase.table('videos').insert(video_data).execute()
        return response.data[0] if response.data else None
    except Exception as e:
        print(f"Error creating video record: {e}")
        return None

def update_video_status(video_id: str, status: str, video_url: Optional[str] = None,
                       thumbnail_url: Optional[str] = None) -> bool:
    """Update video status and URLs"""
    try:
        update_data = {'status': status}
        if video_url:
            update_data['video_url'] = video_url
        if thumbnail_url:
            update_data['thumbnail_url'] = thumbnail_url
        if status == 'completed':
            update_data['completed_at'] = datetime.now().isoformat()
        
        supabase.table('videos').update(update_data).eq('id', video_id).execute()
        return True
    except Exception as e:
        print(f"Error updating video status: {e}")
        return False

def get_user_videos(user_id: str, limit: int = 50) -> list:
    """Get all videos for a user"""
    try:
        response = supabase.table('videos').select('*').eq('user_id', user_id).order('created_at', desc=True).limit(limit).execute()
        return response.data if response.data else []
    except Exception as e:
        print(f"Error getting user videos: {e}")
        return []

def get_video_by_id(video_id: str) -> Optional[Dict[str, Any]]:
    """Get a specific video by ID"""
    try:
        response = supabase.table('videos').select('*').eq('id', video_id).execute()
        return response.data[0] if response.data else None
    except Exception as e:
        print(f"Error getting video: {e}")
        return None

def delete_video(video_id: str) -> bool:
    """Delete a video record"""
    try:
        supabase.table('videos').delete().eq('id', video_id).execute()
        return True
    except Exception as e:
        print(f"Error deleting video: {e}")
        return False

def generate_video_api(api_key: str, prompt: str, model_id: str, **kwargs) -> Dict[str, Any]:
    """Call the video generation API"""
    try:
        headers = {
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json'
        }
        
        payload = {
            'prompt': prompt,
            'model': model_id,
            **kwargs
        }
        
        response = requests.post(
            Config.APIFREE_API_URL,
            headers=headers,
            json=payload,
            timeout=300
        )
        
        if response.status_code == 200:
            return {'success': True, 'data': response.json()}
        else:
            return {'success': False, 'error': response.text}
    except Exception as e:
        return {'success': False, 'error': str(e)}

def get_user_stats(user_id: str) -> Dict[str, Any]:
    """Get user statistics"""
    try:
        videos = get_user_videos(user_id, limit=1000)
        
        stats = {
            'total_videos': len(videos),
            'completed_videos': len([v for v in videos if v['status'] == 'completed']),
            'pending_videos': len([v for v in videos if v['status'] == 'pending']),
            'failed_videos': len([v for v in videos if v['status'] == 'failed']),
            'total_duration': sum([v.get('duration', 0) or 0 for v in videos if v['status'] == 'completed'])
        }
        
        return stats
    except Exception as e:
        print(f"Error getting user stats: {e}")
        return {}
