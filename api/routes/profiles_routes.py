"""
Profiles API Routes - Modular Version
Handles all profile-related endpoints with service layer
"""
from flask import Blueprint, request, jsonify

from services.profiles_service import ProfilesService
from services.log_service import LogService
from services.settings_service import SettingsService
from services.backup_service import BackupService

# Create blueprint
profiles_bp = Blueprint('profiles', __name__, url_prefix='/api/profiles')

# Initialize services
profiles_service = ProfilesService()
log_service = LogService()
settings_service = SettingsService()
backup_service = BackupService()

@profiles_bp.route('/', methods=['GET'])
def get_profiles():
    """Get all profiles with real-time status from WhatsApp API"""
    try:
        profiles = profiles_service.get_all_profiles()
        return jsonify(profiles)
    except Exception as e:
        return jsonify({'error': 'Failed to fetch profiles'}), 500

@profiles_bp.route('/', methods=['POST'])
def create_profile():
    """Create a new profile"""
    try:
        data = request.get_json()
        profile = profiles_service.create_profile(data)
        return jsonify({'success': True, 'profile': profile})
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': 'Failed to create profile'}), 500

@profiles_bp.route('/<profile_id>', methods=['GET'])
def get_profile(profile_id):
    """Get a specific profile"""
    try:
        profile = profiles_service.get_profile(profile_id)
        if not profile:
            return jsonify({'error': 'Profile not found'}), 404
        return jsonify(profile)
    except Exception as e:
        return jsonify({'error': 'Failed to fetch profile'}), 500

@profiles_bp.route('/<profile_id>', methods=['PUT'])
def update_profile(profile_id):
    """Update a profile"""
    try:
        data = request.get_json()
        profile = profiles_service.update_profile(profile_id, data)
        return jsonify({'success': True, 'profile': profile})
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': 'Failed to update profile'}), 500

@profiles_bp.route('/<profile_id>', methods=['DELETE'])
def delete_profile(profile_id):
    """Delete a profile and terminate its WhatsApp session"""
    try:
        success = profiles_service.delete_profile(profile_id)
        if success:
            return jsonify({'success': True, 'message': 'Profile deleted successfully'})
        else:
            return jsonify({'error': 'Failed to delete profile'}), 500
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': 'Failed to delete profile'}), 500

@profiles_bp.route('/<profile_id>/connect', methods=['POST'])
def connect_profile(profile_id):
    """Connect a profile to WhatsApp"""
    try:
        result = profiles_service.connect_profile(profile_id)
        return jsonify(result)
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': 'Failed to connect profile'}), 500

@profiles_bp.route('/<profile_id>/qr', methods=['GET'])
def get_profile_qr(profile_id):
    """Get QR code for profile connection"""
    try:
        result = profiles_service.get_profile_qr(profile_id)
        if result:
            return jsonify(result)
        else:
            return jsonify({'error': 'Failed to get QR code'}), 500
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': 'Failed to get QR code'}), 500

@profiles_bp.route('/<profile_id>/status', methods=['GET'])
def get_profile_status(profile_id):
    """Get profile connection status"""
    try:
        result = profiles_service.get_profile_status(profile_id)
        if result:
            return jsonify(result)
        else:
            return jsonify({'error': 'Failed to get profile status'}), 500
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': 'Failed to get profile status'}), 500

@profiles_bp.route('/<profile_id>/disconnect', methods=['POST'])
def disconnect_profile(profile_id):
    """Disconnect a profile"""
    try:
        success = profiles_service.disconnect_profile(profile_id)
        if success:
            return jsonify({'success': True, 'message': 'Profile disconnected successfully'})
        else:
            return jsonify({'error': 'Failed to disconnect profile'}), 500
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': 'Failed to disconnect profile'}), 500

@profiles_bp.route('/<profile_id>/send-message', methods=['POST'])
def send_message(profile_id):
    """Send message from a profile"""
    try:
        data = request.get_json()
        message = profiles_service.send_message(profile_id, data)
        return jsonify({'success': True, 'message': message})
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': 'Failed to send message'}), 500

@profiles_bp.route('/webhook/status', methods=['POST'])
def webhook_status_update():
    """Webhook endpoint for WhatsApp status updates"""
    try:
        data = request.get_json()
        success = profiles_service.process_webhook(data)
        if success:
            return jsonify({'success': True, 'message': 'Status updated'})
        else:
            return jsonify({'success': False, 'message': 'Webhook processing failed'}), 400
    except Exception as e:
        return jsonify({'success': False, 'message': 'Webhook processing failed'}), 500

@profiles_bp.route('/force-disconnect/<profile_id>', methods=['POST'])
def force_disconnect_profile(profile_id):
    """Force disconnect a profile and clean up its session"""
    try:
        result = profiles_service.force_disconnect_profile(profile_id)
        return jsonify(result)
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': 'Failed to disconnect profile'}), 500

@profiles_bp.route('/cleanup-sessions', methods=['POST'])
def cleanup_sessions():
    """Clean up all inactive sessions to prevent memory leaks"""
    try:
        success = profiles_service.cleanup_all_sessions()
        if success:
            return jsonify({'success': True, 'message': 'All sessions cleaned up successfully'})
        else:
            return jsonify({'error': 'Failed to cleanup sessions'}), 500
    except Exception as e:
        return jsonify({'error': 'Failed to cleanup sessions'}), 500

@profiles_bp.route('/stats', methods=['GET'])
def get_dashboard_stats():
    """Get real-time dashboard statistics"""
    try:
        stats = profiles_service.get_dashboard_stats()
        return jsonify(stats)
    except Exception as e:
        return jsonify({'error': 'Failed to fetch dashboard stats'}), 500

# Settings endpoints
@profiles_bp.route('/settings', methods=['GET'])
def get_settings():
    """Get current bot settings"""
    try:
        # Get active manager from connected profiles
        from models.data_store import mock_profiles
        connected_profiles = [p for p in mock_profiles if p.get('status') == 'connected']
        active_manager = connected_profiles[0]['name'] if connected_profiles else None
        
        settings = settings_service.get_settings(active_manager)
        return jsonify(settings)
    except Exception as e:
        return jsonify({'error': 'Failed to fetch settings'}), 500

@profiles_bp.route('/settings', methods=['POST'])
def save_settings():
    """Save bot settings"""
    try:
        data = request.get_json()
        
        # Get active manager from connected profiles
        from models.data_store import mock_profiles
        connected_profiles = [p for p in mock_profiles if p.get('status') == 'connected']
        active_manager = connected_profiles[0]['name'] if connected_profiles else None
        
        success = settings_service.save_settings(data, active_manager)
        if success:
            return jsonify({'success': True, 'settings': data})
        else:
            return jsonify({'error': 'Failed to save settings'}), 500
    except Exception as e:
        return jsonify({'error': 'Failed to save settings'}), 500

@profiles_bp.route('/settings/reset', methods=['POST'])
def reset_settings():
    """Reset settings to defaults"""
    try:
        # Get active manager from connected profiles
        from models.data_store import mock_profiles
        connected_profiles = [p for p in mock_profiles if p.get('status') == 'connected']
        active_manager = connected_profiles[0]['name'] if connected_profiles else None
        
        settings = settings_service.reset_settings(active_manager)
        return jsonify({'success': True, 'settings': settings})
    except Exception as e:
        return jsonify({'error': 'Failed to reset settings'}), 500

# Backup endpoints
@profiles_bp.route('/system/backup/create', methods=['POST'])
def create_backup():
    """Create system backup"""
    try:
        backup_result = backup_service.create_backup()
        if backup_result:
            return jsonify(backup_result)
        else:
            return jsonify({'error': 'Failed to create backup'}), 500
    except Exception as e:
        return jsonify({'error': 'Failed to create backup'}), 500

@profiles_bp.route('/system/backup/restore', methods=['POST'])
def restore_backup():
    """Restore system from backup"""
    try:
        data = request.get_json()
        backup = data.get('backup', {})
        
        success = backup_service.restore_backup(backup)
        if success:
            return jsonify({'success': True, 'message': 'System restored successfully'})
        else:
            return jsonify({'error': 'Failed to restore backup'}), 500
    except Exception as e:
        return jsonify({'error': 'Failed to restore backup'}), 500

# Log endpoints
@profiles_bp.route('/logs/detailed', methods=['GET'])
def get_detailed_logs():
    """Get detailed system logs with pagination"""
    try:
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('per_page', 50))
        level = request.args.get('level', '')
        
        result = log_service.get_logs(page, per_page, level)
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': 'Failed to fetch logs'}), 500

@profiles_bp.route('/logs/export', methods=['POST'])
def export_logs():
    """Export logs to file"""
    try:
        data = request.get_json() or {}
        format_type = data.get('format', 'json')
        level = data.get('level', '')
        days = int(data.get('days', 7))
        
        result = log_service.export_logs(format_type, level, days)
        if result:
            return jsonify(result)
        else:
            return jsonify({'error': 'Failed to export logs'}), 500
    except Exception as e:
        return jsonify({'error': 'Failed to export logs'}), 500

@profiles_bp.route('/logs/clear', methods=['POST'])
def clear_logs():
    """Clear system logs"""
    try:
        data = request.get_json() or {}
        level = data.get('level', '')
        days = int(data.get('days', 0))
        
        result = log_service.clear_logs(level, days)
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': 'Failed to clear logs'}), 500 