from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from backend.utils import (
    create_video_record, update_video_status, get_user_videos,
    get_video_by_id, delete_video, generate_video_api, get_user_by_id,
    update_user_credits
)
from config import Config
import threading

videos_bp = Blueprint('videos', __name__)

def process_video_generation(video_id: str, user_id: str, api_key: str,
                            prompt: str, model_id: str, **kwargs):
    """Background task to generate video"""
    try:
        # Call the video generation API
        result = generate_video_api(api_key, prompt, model_id, **kwargs)
        
        if result['success']:
            video_url = result['data'].get('video_url')
            thumbnail_url = result['data'].get('thumbnail_url')
            update_video_status(video_id, 'completed', video_url, thumbnail_url)
        else:
            update_video_status(video_id, 'failed')
            print(f"Video generation failed: {result.get('error')}")
    
    except Exception as e:
        print(f"Error in video generation: {e}")
        update_video_status(video_id, 'failed')

@videos_bp.route('/generate', methods=['POST'])
@jwt_required()
def generate_video():
    """Generate a new video"""
    try:
        user_id = get_jwt_identity()
        user = get_user_by_id(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        data = request.get_json()
        
        # Extract parameters
        title = data.get('title', 'Untitled Video')
        prompt = data.get('prompt', '')
        model_id = data.get('model_id', 'Skywork/SkyReels-V2-T2V-14B-540P')
        resolution = data.get('resolution', '540P')
        num_frames = data.get('num_frames', 97)
        inference_steps = data.get('inference_steps', 30)
        guidance_scale = data.get('guidance_scale', 6.0)
        shift = data.get('shift', 8.0)
        fps = data.get('fps', 24)
        seed = data.get('seed')
        
        # Validation
        if not prompt:
            return jsonify({'error': 'Prompt is required'}), 400
        
        if len(prompt) > 1000:
            return jsonify({'error': 'Prompt too long (max 1000 characters)'}), 400
        
        # Check user credits
        if user['credits'] < 10:
            return jsonify({'error': 'Insufficient credits'}), 400
        
        # Get API key (user's key or default)
        api_key = user.get('api_key') or Config.APIFREE_API_KEY
        if not api_key:
            return jsonify({'error': 'API key not configured'}), 400
        
        # Create video record
        video = create_video_record(
            user_id, title, prompt, model_id, resolution, num_frames
        )
        
        if not video:
            return jsonify({'error': 'Failed to create video record'}), 500
        
        # Deduct credits
        update_user_credits(user_id, user['credits'] - 10)
        
        # Start video generation in background
        generation_params = {
            'resolution': resolution,
            'num_frames': num_frames,
            'num_inference_steps': inference_steps,
            'guidance_scale': guidance_scale,
            'shift': shift,
            'fps': fps
        }
        
        if seed:
            generation_params['seed'] = seed
        
        thread = threading.Thread(
            target=process_video_generation,
            args=(video['id'], user_id, api_key, prompt, model_id),
            kwargs=generation_params
        )
        thread.daemon = True
        thread.start()
        
        return jsonify({
            'message': 'Video generation started',
            'video': video
        }), 202
    
    except Exception as e:
        print(f"Generate video error: {e}")
        return jsonify({'error': 'Failed to start video generation'}), 500

@videos_bp.route('', methods=['GET'])
@jwt_required()
def list_videos():
    """Get user's videos"""
    try:
        user_id = get_jwt_identity()
        limit = request.args.get('limit', 50, type=int)
        
        videos = get_user_videos(user_id, limit)
        
        return jsonify({
            'videos': videos,
            'count': len(videos)
        }), 200
    
    except Exception as e:
        print(f"List videos error: {e}")
        return jsonify({'error': 'Failed to get videos'}), 500

@videos_bp.route('/<video_id>', methods=['GET'])
@jwt_required()
def get_video(video_id):
    """Get a specific video"""
    try:
        user_id = get_jwt_identity()
        video = get_video_by_id(video_id)
        
        if not video:
            return jsonify({'error': 'Video not found'}), 404
        
        if video['user_id'] != user_id:
            return jsonify({'error': 'Unauthorized'}), 403
        
        return jsonify({'video': video}), 200
    
    except Exception as e:
        print(f"Get video error: {e}")
        return jsonify({'error': 'Failed to get video'}), 500

@videos_bp.route('/<video_id>', methods=['DELETE'])
@jwt_required()
def remove_video(video_id):
    """Delete a video"""
    try:
        user_id = get_jwt_identity()
        video = get_video_by_id(video_id)
        
        if not video:
            return jsonify({'error': 'Video not found'}), 404
        
        if video['user_id'] != user_id:
            return jsonify({'error': 'Unauthorized'}), 403
        
        if delete_video(video_id):
            return jsonify({'message': 'Video deleted successfully'}), 200
        else:
            return jsonify({'error': 'Failed to delete video'}), 500
    
    except Exception as e:
        print(f"Delete video error: {e}")
        return jsonify({'error': 'Failed to delete video'}), 500
