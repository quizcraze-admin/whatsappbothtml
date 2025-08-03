"""
System information, metrics, performance, health and stats routes
"""
from flask import Blueprint, jsonify

from utils.system_status import system_status_utils
from models.data_store import mock_profiles, log_error

# Create blueprint
info_bp = Blueprint('info', __name__, url_prefix='/api')

@info_bp.route('/system/info', methods=['GET'])
def get_system_info():
    """Get system information"""
    try:
        system_info = system_status_utils.get_system_info()
        return jsonify(system_info)
    except Exception as e:
        log_error(f"Error fetching system info: {str(e)}")
        return jsonify({'error': 'Failed to fetch system info'}), 500

@info_bp.route('/system/metrics', methods=['GET'])
def get_system_metrics():
    """Get system metrics"""
    try:
        metrics = system_status_utils.get_system_metrics()
        return jsonify(metrics)
    except Exception as e:
        log_error(f"Error fetching system metrics: {str(e)}")
        return jsonify({'error': 'Failed to fetch system metrics'}), 500

@info_bp.route('/dashboard/performance', methods=['GET'])
def get_dashboard_performance():
    """Get real-time system performance metrics"""
    try:
        performance = system_status_utils.get_performance_metrics()
        return jsonify(performance)
    except Exception as e:
        log_error(f"Dashboard performance error: {str(e)}")
        return jsonify({'error': 'Failed to get performance metrics'}), 500

@info_bp.route('/dashboard/health', methods=['GET'])
def get_dashboard_health():
    """Get real-time system health status"""
    try:
        health = system_status_utils.get_health_status()
        return jsonify(health)
    except Exception as e:
        log_error(f"Dashboard health error: {str(e)}")
        return jsonify({'error': 'Failed to get health status'}), 500

@info_bp.route('/dashboard/stats', methods=['GET'])
def get_dashboard_stats():
    """Get real-time dashboard statistics"""
    try:
        # Get current profiles with real-time status
        profiles = mock_profiles.copy()
        
        # Try to get active sessions from WhatsApp API
        try:
            from utils.http_utils import whatsapp_client
            
            # Update profile statuses based on WhatsApp API
            for profile in profiles:
                try:
                    status_response = whatsapp_client.get(f"/session/status/{profile['id']}")
                    if status_response:
                        whatsapp_status = status_response.get('state') or status_response.get('status')
                        
                        # Update profile status based on WhatsApp API response
                        if whatsapp_status == 'CONNECTED' or whatsapp_status == 'connected':
                            profile['status'] = 'connected'
                        elif whatsapp_status == 'QRCODE' or whatsapp_status == 'qr':
                            profile['status'] = 'connecting'
                        elif whatsapp_status == 'DISCONNECTED' or whatsapp_status == 'disconnected':
                            profile['status'] = 'disconnected'
                        elif whatsapp_status == 'STARTING' or whatsapp_status == 'starting':
                            profile['status'] = 'connecting'
                except Exception as e:
                    log_error(f"Error checking status for profile {profile['id']}: {str(e)}")
                    pass
                        
        except Exception as e:
            log_error(f"Error fetching WhatsApp API sessions: {str(e)}")
        
        total_profiles = len(profiles)
        connected_profiles = len([p for p in profiles if p.get('status') == 'connected'])
        connecting_profiles = len([p for p in profiles if p.get('status') == 'connecting'])
        disconnected_profiles = len([p for p in profiles if p.get('status') == 'disconnected'])
        
        # Calculate total messages sent today (mock data for now)
        total_messages = sum(p.get('message_count', 0) for p in profiles)
        
        # Calculate active campaigns (profiles that are connected)
        active_campaigns = connected_profiles
        
        stats = {
            'total_profiles': total_profiles,
            'connected_profiles': connected_profiles,
            'connecting_profiles': connecting_profiles,
            'disconnected_profiles': disconnected_profiles,
            'total_messages': total_messages,
            'active_campaigns': active_campaigns,
            'success_rate': round((connected_profiles / total_profiles * 100) if total_profiles > 0 else 0, 1),
            'last_updated': system_status_utils.get_system_info().get('timestamp', ''),
            'profiles': {
                'active': connected_profiles,
                'total': total_profiles,
                'connecting': connecting_profiles,
                'disconnected': disconnected_profiles
            }
        }
        
        return jsonify(stats)
        
    except Exception as e:
        log_error(f"Error fetching dashboard stats: {str(e)}")
        return jsonify({'error': 'Failed to fetch dashboard stats'}), 500 