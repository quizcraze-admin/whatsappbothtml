"""
Connection API routes
"""
from flask import Blueprint, jsonify
from services.connection_service import ConnectionService

connection_bp = Blueprint('connection', __name__)
connection_service = ConnectionService()

@connection_bp.route('/api/connection/status', methods=['GET'])
def get_connection_status():
    """Get WhatsApp connection status"""
    result = connection_service.get_connection_status()
    if 'error' in result:
        return jsonify(result), 500
    return jsonify(result)

@connection_bp.route('/api/connection/status/<profile_id>', methods=['GET'])
def get_profile_connection_status(profile_id):
    """Get connection status for specific profile"""
    result, status_code = connection_service.get_profile_connection_status(profile_id)
    return jsonify(result), status_code if status_code else 200

@connection_bp.route('/api/connection/overview', methods=['GET'])
def get_connection_overview():
    """Get connection overview statistics"""
    result = connection_service.get_connection_overview()
    if isinstance(result, tuple):
        return jsonify(result[0]), result[1] if len(result) > 1 else 200
    return jsonify(result)

@connection_bp.route('/api/connection/stats', methods=['GET'])
def get_real_time_stats():
    """Get real-time connection statistics"""
    result = connection_service.get_real_time_stats()
    return jsonify(result) 