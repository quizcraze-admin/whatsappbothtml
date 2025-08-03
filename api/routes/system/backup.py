"""
System backup routes
"""
from flask import Blueprint, request, jsonify
from datetime import datetime
import uuid

from config.settings import current_settings
from models.data_store import mock_profiles, log_error

# Create blueprint
backup_bp = Blueprint('backup', __name__, url_prefix='/api')

@backup_bp.route('/system/backup', methods=['POST'])
def create_backup():
    """Create system backup"""
    try:
        backup_id = str(uuid.uuid4())[:8]
        timestamp = datetime.now().isoformat()
        
        # Create backup data
        backup_data = {
            'backup_id': backup_id,
            'timestamp': timestamp,
            'settings': current_settings.copy(),
            'profiles': mock_profiles.copy(),
            'templates': [],  # Will be implemented
            'campaigns': [],  # Will be implemented
            'version': '1.0.0'
        }
        
        return jsonify({
            'success': True,
            'backup': backup_data
        })
    except Exception as e:
        log_error(f"Error creating backup: {str(e)}")
        return jsonify({'error': 'Failed to create backup'}), 500

@backup_bp.route('/system/backup/restore', methods=['POST'])
def restore_backup():
    """Restore system from backup"""
    try:
        data = request.get_json()
        
        if not data or 'backup' not in data:
            return jsonify({'error': 'Invalid backup data'}), 400
        
        backup = data['backup']
        
        # Restore settings
        if 'settings' in backup:
            current_settings.clear()
            current_settings.update(backup['settings'])
        
        # Restore profiles (if implemented)
        if 'profiles' in backup:
            mock_profiles.clear()
            mock_profiles.extend(backup['profiles'])
        
        return jsonify({
            'success': True,
            'message': 'Backup restored successfully'
        })
    except Exception as e:
        log_error(f"Error restoring backup: {str(e)}")
        return jsonify({'error': 'Failed to restore backup'}), 500 