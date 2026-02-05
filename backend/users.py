from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from backend.utils import get_user_by_id, get_user_stats, supabase
from datetime import datetime

users_bp = Blueprint('users', __name__)

@users_bp.route('/stats', methods=['GET'])
@jwt_required()
def get_stats():
    """Get user statistics"""
    try:
        user_id = get_jwt_identity()
        user = get_user_by_id(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        stats = get_user_stats(user_id)
        stats['credits'] = user['credits']
        
        return jsonify({'stats': stats}), 200
    
    except Exception as e:
        print(f"Get stats error: {e}")
        return jsonify({'error': 'Failed to get statistics'}), 500

@users_bp.route('/settings', methods=['PUT'])
@jwt_required()
def update_settings():
    """Update user settings"""
    try:
        user_id = get_jwt_identity()
        user = get_user_by_id(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        data = request.get_json()
        
        # Update allowed fields
        update_data = {}
        
        if 'api_key' in data:
            update_data['api_key'] = data['api_key']
        
        if 'username' in data:
            username = data['username'].strip()
            if len(username) >= 3:
                update_data['username'] = username
            else:
                return jsonify({'error': 'Username must be at least 3 characters'}), 400
        
        if not update_data:
            return jsonify({'error': 'No valid fields to update'}), 400
        
        update_data['updated_at'] = datetime.now().isoformat()
        
        # Update in database
        supabase.table('users').update(update_data).eq('id', user_id).execute()
        
        # Get updated user
        updated_user = get_user_by_id(user_id)
        
        return jsonify({
            'message': 'Settings updated successfully',
            'user': {
                'id': updated_user['id'],
                'email': updated_user['email'],
                'username': updated_user['username'],
                'credits': updated_user['credits'],
                'api_key': updated_user.get('api_key')
            }
        }), 200
    
    except Exception as e:
        print(f"Update settings error: {e}")
        return jsonify({'error': 'Failed to update settings'}), 500
