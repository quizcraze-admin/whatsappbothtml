"""
System settings routes
"""
from flask import Blueprint, request, jsonify

from config.settings import current_settings, default_settings
from models.data_store import mock_profiles, log_error

# Create blueprint
settings_bp = Blueprint('settings', __name__, url_prefix='/api')

@settings_bp.route('/settings', methods=['GET'])
def get_settings():
    """Get current application settings"""
    try:
        # Get active manager from connected profiles
        active_profiles = [p for p in mock_profiles if p.get('status') == 'connected']
        active_manager = active_profiles[0].get('name', 'No Active Profile') if active_profiles else 'No Active Profile'
        
        settings_with_manager = current_settings.copy()
        settings_with_manager['active_manager'] = active_manager
        
        return jsonify(settings_with_manager)
    except Exception as e:
        log_error(f"Error fetching settings: {str(e)}")
        return jsonify({'error': 'Failed to fetch settings'}), 500

@settings_bp.route('/settings', methods=['POST'])
def update_settings():
    """Update application settings"""
    try:
        data = request.get_json()
        
        # Update current settings
        for key, value in data.items():
            if key in current_settings:
                current_settings[key] = value
        
        return jsonify({'success': True, 'message': 'Settings updated successfully'})
    except Exception as e:
        log_error(f"Error updating settings: {str(e)}")
        return jsonify({'error': 'Failed to update settings'}), 500

@settings_bp.route('/settings/reset', methods=['POST'])
def reset_settings():
    """Reset settings to defaults"""
    try:
        current_settings.clear()
        current_settings.update(default_settings)
        
        return jsonify({'success': True, 'message': 'Settings reset to defaults'})
    except Exception as e:
        log_error(f"Error resetting settings: {str(e)}")
        return jsonify({'error': 'Failed to reset settings'}), 500 