"""
Analytics API Routes
Handles all analytics-related endpoints
"""
from flask import Blueprint, request, jsonify
from datetime import datetime, timedelta
import random

from models.data_store import mock_profiles, mock_campaigns, mock_incoming_messages, log_error

# Create blueprint
analytics_bp = Blueprint('analytics', __name__, url_prefix='/api/analytics')

@analytics_bp.route('/overview', methods=['GET'])
def get_analytics_overview():
    """Get analytics overview data"""
    try:
        # Calculate basic metrics
        total_profiles = len(mock_profiles)
        connected_profiles = len([p for p in mock_profiles if p.get('status') == 'connected'])
        total_campaigns = len(mock_campaigns)
        active_campaigns = len([c for c in mock_campaigns if c.get('status') == 'running'])
        total_messages = len(mock_incoming_messages)
        
        # Calculate success rates
        delivered_messages = len([m for m in mock_incoming_messages if m.get('status') == 'delivered'])
        success_rate = (delivered_messages / total_messages * 100) if total_messages > 0 else 0
        
        # Generate time-based data
        now = datetime.now()
        last_7_days = [(now - timedelta(days=i)).strftime('%Y-%m-%d') for i in range(7)]
        
        # Simulate daily message counts
        daily_messages = []
        for date in last_7_days:
            count = random.randint(10, 50)
            daily_messages.append({
                'date': date,
                'count': count,
                'delivered': int(count * 0.85),
                'failed': int(count * 0.15)
            })
        
        overview = {
            'total_profiles': total_profiles,
            'connected_profiles': connected_profiles,
            'connection_rate': (connected_profiles / total_profiles * 100) if total_profiles > 0 else 0,
            'total_campaigns': total_campaigns,
            'active_campaigns': active_campaigns,
            'total_messages': total_messages,
            'delivered_messages': delivered_messages,
            'success_rate': round(success_rate, 2),
            'daily_messages': daily_messages,
            'last_updated': now.isoformat()
        }
        
        return jsonify(overview)
    except Exception as e:
        log_error(f"Error fetching analytics overview: {str(e)}")
        return jsonify({'error': 'Failed to fetch analytics overview'}), 500

@analytics_bp.route('/charts', methods=['GET'])
def get_analytics_charts():
    """Get chart data for analytics"""
    try:
        # Generate chart data
        now = datetime.now()
        
        # Message activity chart (last 30 days)
        message_activity = []
        for i in range(30):
            date = now - timedelta(days=i)
            message_activity.append({
                'date': date.strftime('%Y-%m-%d'),
                'sent': random.randint(5, 25),
                'delivered': random.randint(4, 22),
                'failed': random.randint(1, 5)
            })
        
        # Profile status chart
        profile_status = {
            'connected': len([p for p in mock_profiles if p.get('status') == 'connected']),
            'disconnected': len([p for p in mock_profiles if p.get('status') == 'disconnected']),
            'connecting': len([p for p in mock_profiles if p.get('status') == 'connecting'])
        }
        
        # Campaign performance chart
        campaign_performance = []
        for campaign in mock_campaigns[:5]:  # Top 5 campaigns
            campaign_performance.append({
                'name': campaign.get('name', 'Unknown'),
                'sent': campaign.get('sent_count', 0),
                'delivered': campaign.get('delivered_count', 0),
                'failed': campaign.get('failed_count', 0),
                'success_rate': campaign.get('success_rate', 0)
            })
        
        charts = {
            'message_activity': message_activity,
            'profile_status': profile_status,
            'campaign_performance': campaign_performance,
            'last_updated': now.isoformat()
        }
        
        return jsonify(charts)
    except Exception as e:
        log_error(f"Error fetching analytics charts: {str(e)}")
        return jsonify({'error': 'Failed to fetch analytics charts'}), 500

@analytics_bp.route('/performance', methods=['GET'])
def get_performance_analytics():
    """Get performance analytics data"""
    try:
        # Calculate real performance data from campaigns
        total_messages = sum(c.get('sent_count', 0) for c in mock_campaigns)
        delivered_messages = sum(c.get('delivered_count', 0) for c in mock_campaigns)
        failed_messages = sum(c.get('failed_count', 0) for c in mock_campaigns)
        pending_messages = total_messages - delivered_messages - failed_messages
        
        delivery_rate = (delivered_messages / total_messages * 100) if total_messages > 0 else 0
        success_rate = ((delivered_messages + failed_messages) / total_messages * 100) if total_messages > 0 else 0
        
        performance = {
            'delivered_messages': delivered_messages,
            'failed_messages': failed_messages,
            'pending_messages': pending_messages,
            'delivery_rate': round(delivery_rate, 1),
            'success_rate': round(success_rate, 1),
            'last_updated': datetime.now().isoformat()
        }
        
        return jsonify(performance)
    except Exception as e:
        log_error(f"Error fetching performance analytics: {str(e)}")
        return jsonify({'error': 'Failed to fetch performance analytics'}), 500

@analytics_bp.route('/engagement', methods=['GET'])
def get_engagement_analytics():
    """Get engagement analytics data"""
    try:
        # Simulate engagement metrics
        now = datetime.now()
        
        # Daily engagement
        daily_engagement = []
        for i in range(7):
            date = now - timedelta(days=i)
            daily_engagement.append({
                'date': date.strftime('%Y-%m-%d'),
                'messages_sent': random.randint(20, 100),
                'messages_received': random.randint(5, 30),
                'active_profiles': random.randint(2, 8),
                'response_rate': round(random.uniform(15, 45), 2)
            })
        
        # Profile engagement
        profile_engagement = []
        for profile in mock_profiles[:5]:  # Top 5 profiles
            profile_engagement.append({
                'name': profile.get('name', 'Unknown'),
                'message_count': profile.get('message_count', 0),
                'last_activity': profile.get('last_connected'),
                'status': profile.get('status', 'unknown')
            })
        
        engagement = {
            'daily_engagement': daily_engagement,
            'profile_engagement': profile_engagement,
            'average_response_rate': round(sum(d['response_rate'] for d in daily_engagement) / len(daily_engagement), 2),
            'last_updated': now.isoformat()
        }
        
        return jsonify(engagement)
    except Exception as e:
        log_error(f"Error fetching engagement analytics: {str(e)}")
        return jsonify({'error': 'Failed to fetch engagement analytics'}), 500

@analytics_bp.route('/errors', methods=['GET'])
def get_error_analytics():
    """Get error analytics data"""
    try:
        # Simulate error data
        now = datetime.now()
        
        # Error types
        error_types = {
            'connection_failed': random.randint(5, 15),
            'message_delivery_failed': random.randint(10, 25),
            'qr_code_expired': random.randint(2, 8),
            'api_timeout': random.randint(3, 12),
            'invalid_number': random.randint(1, 5)
        }
        
        # Daily errors
        daily_errors = []
        for i in range(7):
            date = now - timedelta(days=i)
            daily_errors.append({
                'date': date.strftime('%Y-%m-%d'),
                'total_errors': random.randint(5, 20),
                'connection_errors': random.randint(1, 5),
                'delivery_errors': random.randint(2, 8),
                'other_errors': random.randint(1, 3)
            })
        
        errors = {
            'error_types': error_types,
            'daily_errors': daily_errors,
            'total_errors': sum(error_types.values()),
            'error_rate': round((sum(error_types.values()) / 100) * 100, 2),  # Simulated error rate
            'last_updated': now.isoformat()
        }
        
        return jsonify(errors)
    except Exception as e:
        log_error(f"Error fetching error analytics: {str(e)}")
        return jsonify({'error': 'Failed to fetch error analytics'}), 500 