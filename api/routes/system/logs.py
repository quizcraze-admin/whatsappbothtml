"""
System logs routes
"""
from flask import Blueprint, request, jsonify
from datetime import datetime

from models.data_store import system_logs, log_error

# Create blueprint
logs_bp = Blueprint('logs', __name__, url_prefix='/api')

@logs_bp.route('/logs/detailed', methods=['GET'])
def get_detailed_logs():
    """Get detailed system logs"""
    try:
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('per_page', 50))
        
        # Calculate pagination
        start_index = (page - 1) * per_page
        end_index = start_index + per_page
        
        logs = system_logs[start_index:end_index]
        
        # Calculate statistics
        stats = {
            'error_count': len([log for log in system_logs if log.get('level') == 'error']),
            'warning_count': len([log for log in system_logs if log.get('level') == 'warning']),
            'info_count': len([log for log in system_logs if log.get('level') == 'info']),
            'success_count': len([log for log in system_logs if log.get('level') == 'success'])
        }
        
        return jsonify({
            'logs': logs,
            'stats': stats,
            'total': len(system_logs),
            'page': page,
            'per_page': per_page
        })
    except Exception as e:
        log_error(f"Error fetching detailed logs: {str(e)}")
        return jsonify({'error': 'Failed to fetch logs'}), 500

@logs_bp.route('/logs/export', methods=['POST'])
def export_logs():
    """Export system logs"""
    try:
        # Create export data
        export_data = {
            'exported_at': datetime.now().isoformat(),
            'total_logs': len(system_logs),
            'logs': system_logs
        }
        
        return jsonify({
            'success': True,
            'export': export_data
        })
    except Exception as e:
        log_error(f"Error exporting logs: {str(e)}")
        return jsonify({'error': 'Failed to export logs'}), 500

@logs_bp.route('/logs/clear', methods=['POST'])
def clear_logs():
    """Clear system logs"""
    try:
        system_logs.clear()
        
        return jsonify({
            'success': True,
            'message': 'System logs cleared successfully'
        })
    except Exception as e:
        log_error(f"Error clearing logs: {str(e)}")
        return jsonify({'error': 'Failed to clear logs'}), 500 