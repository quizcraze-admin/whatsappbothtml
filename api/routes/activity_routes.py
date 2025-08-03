"""
Activity API Routes
Handles all activity-related endpoints
"""
from flask import Blueprint, request, jsonify
from datetime import datetime, timedelta
import random

from models.data_store import mock_campaigns, mock_profiles, log_activity, log_error

# Create blueprint
activity_bp = Blueprint('activity', __name__, url_prefix='/api/activity')

# Mock activity data
mock_activities = [
    {
        'id': 'activity_1',
        'action': 'Campaign Started',
        'description': 'Welcome Campaign started successfully',
        'timestamp': (datetime.now() - timedelta(minutes=5)).isoformat(),
        'type': 'campaign',
        'status': 'success'
    },
    {
        'id': 'activity_2',
        'action': 'Profile Connected',
        'description': 'Profile "Manager1" connected to WhatsApp',
        'timestamp': (datetime.now() - timedelta(minutes=15)).isoformat(),
        'type': 'profile',
        'status': 'success'
    },
    {
        'id': 'activity_3',
        'action': 'Message Delivered',
        'description': '50 messages delivered from Welcome Campaign',
        'timestamp': (datetime.now() - timedelta(minutes=30)).isoformat(),
        'type': 'message',
        'status': 'success'
    },
    {
        'id': 'activity_4',
        'action': 'Campaign Paused',
        'description': 'Promotion Campaign paused by user',
        'timestamp': (datetime.now() - timedelta(hours=1)).isoformat(),
        'type': 'campaign',
        'status': 'warning'
    },
    {
        'id': 'activity_5',
        'action': 'Profile Disconnected',
        'description': 'Profile "Manager2" disconnected from WhatsApp',
        'timestamp': (datetime.now() - timedelta(hours=2)).isoformat(),
        'type': 'profile',
        'status': 'error'
    }
]

@activity_bp.route('/', methods=['GET'])
def get_activity():
    """Get all activity logs"""
    try:
        # Generate real-time activity from campaigns and profiles
        activities = []
        
        # Campaign activities
        for campaign in mock_campaigns:
            if campaign.get('status') == 'running':
                activities.append({
                    'id': f"campaign_{campaign['id']}",
                    'action': 'Campaign Running',
                    'description': f"Campaign '{campaign['name']}' is running ({campaign.get('progress', 0)}% complete)",
                    'timestamp': datetime.now().isoformat(),
                    'type': 'campaign',
                    'status': 'success'
                })
        
        # Profile activities
        for profile in mock_profiles:
            if profile.get('status') == 'connected':
                activities.append({
                    'id': f"profile_{profile['id']}",
                    'action': 'Profile Active',
                    'description': f"Profile '{profile['name']}' is connected and active",
                    'timestamp': datetime.now().isoformat(),
                    'type': 'profile',
                    'status': 'success'
                })
        
        # Combine with mock activities
        all_activities = mock_activities + activities
        
        # Sort by timestamp (newest first)
        all_activities.sort(key=lambda x: x['timestamp'], reverse=True)
        
        return jsonify(all_activities)
    except Exception as e:
        log_error(f"Error fetching activity: {str(e)}")
        return jsonify({'error': 'Failed to fetch activity'}), 500

@activity_bp.route('/recent', methods=['GET'])
def get_recent_activity():
    """Get recent activity (last 24 hours)"""
    try:
        now = datetime.now()
        yesterday = now - timedelta(days=1)
        
        recent_activities = [
            activity for activity in mock_activities
            if datetime.fromisoformat(activity['timestamp']) > yesterday
        ]
        
        return jsonify(recent_activities)
    except Exception as e:
        log_error(f"Error fetching recent activity: {str(e)}")
        return jsonify({'error': 'Failed to fetch recent activity'}), 500

@activity_bp.route('/campaigns', methods=['GET'])
def get_campaign_activity():
    """Get campaign-specific activity for campaigns page"""
    try:
        # Generate real-time campaign activities
        campaign_activities = []
        
        # Campaign activities from mock data
        for campaign in mock_campaigns:
            if campaign.get('status') == 'running':
                campaign_activities.append({
                    'id': f"campaign_{campaign['id']}",
                    'action': 'Campaign Running',
                    'description': f"Campaign '{campaign['name']}' is running ({campaign.get('progress', 0)}% complete)",
                    'timestamp': datetime.now().isoformat(),
                    'type': 'campaign',
                    'status': 'success'
                })
            elif campaign.get('status') == 'paused':
                campaign_activities.append({
                    'id': f"campaign_{campaign['id']}",
                    'action': 'Campaign Paused',
                    'description': f"Campaign '{campaign['name']}' was paused by user",
                    'timestamp': datetime.now().isoformat(),
                    'type': 'campaign',
                    'status': 'warning'
                })
            elif campaign.get('status') == 'completed':
                campaign_activities.append({
                    'id': f"campaign_{campaign['id']}",
                    'action': 'Campaign Completed',
                    'description': f"Campaign '{campaign['name']}' completed successfully",
                    'timestamp': datetime.now().isoformat(),
                    'type': 'campaign',
                    'status': 'success'
                })
            elif campaign.get('status') == 'failed':
                campaign_activities.append({
                    'id': f"campaign_{campaign['id']}",
                    'action': 'Campaign Failed',
                    'description': f"Campaign '{campaign['name']}' failed to complete",
                    'timestamp': datetime.now().isoformat(),
                    'type': 'campaign',
                    'status': 'error'
                })
        
        # Add some mock campaign activities for demonstration
        mock_campaign_activities = [
            {
                'id': 'mock_campaign_1',
                'action': 'Campaign Created',
                'description': 'Welcome Campaign created successfully',
                'timestamp': (datetime.now() - timedelta(minutes=10)).isoformat(),
                'type': 'campaign',
                'status': 'success'
            },
            {
                'id': 'mock_campaign_2',
                'action': 'Messages Sent',
                'description': '150 messages sent from Promotion Campaign',
                'timestamp': (datetime.now() - timedelta(minutes=25)).isoformat(),
                'type': 'campaign',
                'status': 'success'
            },
            {
                'id': 'mock_campaign_3',
                'action': 'Campaign Stopped',
                'description': 'Holiday Campaign stopped due to completion',
                'timestamp': (datetime.now() - timedelta(hours=1)).isoformat(),
                'type': 'campaign',
                'status': 'success'
            },
            {
                'id': 'mock_campaign_4',
                'action': 'Template Updated',
                'description': 'Sales template updated for all campaigns',
                'timestamp': (datetime.now() - timedelta(hours=2)).isoformat(),
                'type': 'campaign',
                'status': 'info'
            }
        ]
        
        # Combine real and mock activities
        all_campaign_activities = campaign_activities + mock_campaign_activities
        
        # Sort by timestamp (newest first)
        all_campaign_activities.sort(key=lambda x: x['timestamp'], reverse=True)
        
        return jsonify(all_campaign_activities)
    except Exception as e:
        log_error(f"Error fetching campaign activity: {str(e)}")
        return jsonify({'error': 'Failed to fetch campaign activity'}), 500

@activity_bp.route('/profiles', methods=['GET'])
def get_profile_activity():
    """Get profile-specific activity"""
    try:
        profile_activities = [
            activity for activity in mock_activities
            if activity['type'] == 'profile'
        ]
        
        return jsonify(profile_activities)
    except Exception as e:
        log_error(f"Error fetching profile activity: {str(e)}")
        return jsonify({'error': 'Failed to fetch profile activity'}), 500

@activity_bp.route('/errors', methods=['GET'])
def get_error_activity():
    """Get error activity"""
    try:
        error_activities = [
            activity for activity in mock_activities
            if activity['status'] == 'error'
        ]
        
        return jsonify(error_activities)
    except Exception as e:
        log_error(f"Error fetching error activity: {str(e)}")
        return jsonify({'error': 'Failed to fetch error activity'}), 500 