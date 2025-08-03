"""
System notifications and activity routes
"""
from flask import Blueprint, jsonify

from models.data_store import notifications, system_logs, log_error

# Create blueprint
notifications_bp = Blueprint('notifications', __name__, url_prefix='/api')

@notifications_bp.route('/notifications', methods=['GET'])
def get_notifications():
    """Get all notifications"""
    try:
        return jsonify(notifications)
    except Exception as e:
        log_error(f"Error fetching notifications: {str(e)}")
        return jsonify({'error': 'Failed to fetch notifications'}), 500

@notifications_bp.route('/notifications/mark-all-read', methods=['POST'])
def mark_all_notifications_read():
    """Mark all notifications as read"""
    try:
        # Mark all notifications as read
        updated_count = 0
        for notification in notifications:
            if not notification.get('read', False):
                notification['read'] = True
                updated_count += 1
        
        return jsonify({
            'success': True,
            'updated_count': updated_count,
            'message': f'Marked {updated_count} notifications as read'
        })
        
    except Exception as e:
        log_error(f"Error marking all notifications as read: {str(e)}")
        return jsonify({'error': 'Failed to mark all notifications as read'}), 500

@notifications_bp.route('/notifications/clear-all', methods=['POST'])
def clear_all_notifications():
    """Clear all notifications"""
    try:
        count = len(notifications)
        notifications.clear()
        
        return jsonify({
            'success': True,
            'cleared_count': count,
            'message': f'Cleared {count} notifications'
        })
        
    except Exception as e:
        log_error(f"Error clearing all notifications: {str(e)}")
        return jsonify({'error': 'Failed to clear all notifications'}), 500

@notifications_bp.route('/activity', methods=['GET'])
def get_activity():
    """Get recent system activity"""
    try:
        # Return recent system logs as activity
        return jsonify(system_logs[:20])
    except Exception as e:
        log_error(f"Error fetching activity: {str(e)}")
        return jsonify({'error': 'Failed to fetch activity'}), 500 