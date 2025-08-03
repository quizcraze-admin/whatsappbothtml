"""
Campaigns API Routes
Handles all campaign-related endpoints
"""
from flask import Blueprint, request, jsonify
from datetime import datetime, timedelta
import requests

from models.data_store import mock_campaigns, mock_profiles, add_notification, log_activity, log_error, get_numbers_by_category
from services.campaign_executor import campaign_executor

# Create blueprint
campaigns_bp = Blueprint('campaigns', __name__, url_prefix='/api/campaigns')

# Campaign execution threads (moved to campaign_executor service)

@campaigns_bp.route('/', methods=['GET'])
def get_campaigns():
    """Get all campaigns"""
    try:
        return jsonify(mock_campaigns)
    except Exception as e:
        log_error(f"Error fetching campaigns: {str(e)}")
        return jsonify({'error': 'Failed to fetch campaigns'}), 500

@campaigns_bp.route('/connected-profiles', methods=['GET'])
def get_connected_profiles_for_campaigns():
    """Get connected profiles for campaign creation"""
    try:
        # Use campaign executor to get connected profiles
        connected_profiles = campaign_executor.get_connected_profiles()
        return jsonify({
            'connected_profiles': connected_profiles,
            'total_connected': len(connected_profiles),
            'can_start_campaign': len(connected_profiles) > 0
        })
    except Exception as e:
        log_error(f"Error fetching connected profiles: {str(e)}")
        return jsonify({'error': 'Failed to fetch connected profiles'}), 500

@campaigns_bp.route('/<campaign_id>/start', methods=['POST'])
def start_campaign(campaign_id):
    """Start a campaign"""
    try:
        campaign = next((c for c in mock_campaigns if c['id'] == campaign_id), None)
        if not campaign:
            return jsonify({'error': 'Campaign not found'}), 404
        
        if campaign['status'] == 'running':
            return jsonify({'error': 'Campaign is already running'}), 400
        
        # Check if we have connected profiles from Profiles API
        try:
            profiles_response = requests.get('http://localhost:5001/api/profiles/', timeout=5)
            if profiles_response.status_code == 200:
                profiles_data = profiles_response.json()
                connected_profiles = [p for p in profiles_data if p.get('status') == 'connected']
            else:
                # Fallback to mock profiles if API fails
                connected_profiles = [p for p in mock_profiles if p.get('status') == 'connected']
        except:
            # Fallback to mock profiles if API fails
            connected_profiles = [p for p in mock_profiles if p.get('status') == 'connected']
        
        if not connected_profiles:
            return jsonify({'error': 'No connected profiles available for sending messages'}), 400
        
        # Check if we have numbers in the target category
        target_numbers = get_numbers_by_category(campaign['target_number_category'])
        active_numbers = [n for n in target_numbers if n.get('status') == 'active']
        if not active_numbers:
            return jsonify({'error': 'No active numbers found in the target category'}), 400
        
        # Update campaign status
        campaign['status'] = 'running'
        campaign['started_at'] = datetime.now().isoformat()
        campaign['progress'] = 0
        campaign['total_recipients'] = len(active_numbers)
        campaign['sent_count'] = 0
        campaign['delivered_count'] = 0
        campaign['failed_count'] = 0
        
        # Start campaign execution using campaign executor service
        campaign_executor.start_campaign_thread(campaign_id)
        
        log_activity(f"Campaign '{campaign['name']}' started with {len(active_numbers)} recipients", 'info')
        add_notification("Campaign Started", f"Campaign '{campaign['name']}' has been started", 'success')
        
        return jsonify({'success': True, 'campaign': campaign})
    except Exception as e:
        log_error(f"Error starting campaign: {str(e)}")
        return jsonify({'error': 'Failed to start campaign'}), 500

@campaigns_bp.route('/', methods=['POST'])
def create_campaign():
    """Create a new campaign"""
    try:
        data = request.get_json()
        
        # Validate required fields
        if not data.get('name'):
            return jsonify({'error': 'Campaign name is required'}), 400
        
        if not data.get('template_category'):
            return jsonify({'error': 'Template category is required'}), 400
        
        if not data.get('target_number_category'):
            return jsonify({'error': 'Target number category is required'}), 400
        
        # Check if target category has active numbers
        target_numbers = get_numbers_by_category(data.get('target_number_category'))
        active_numbers = [n for n in target_numbers if n.get('status') == 'active']
        if not active_numbers:
            return jsonify({'error': 'No active numbers found in the target category'}), 400
        
        # Check if we have connected profiles from Profiles API
        try:
            profiles_response = requests.get('http://localhost:5001/api/profiles/', timeout=5)
            if profiles_response.status_code == 200:
                profiles_data = profiles_response.json()
                connected_profiles = [p for p in profiles_data if p.get('status') == 'connected']
            else:
                # Fallback to mock profiles if API fails
                connected_profiles = [p for p in mock_profiles if p.get('status') == 'connected']
        except:
            # Fallback to mock profiles if API fails
            connected_profiles = [p for p in mock_profiles if p.get('status') == 'connected']
        
        if not connected_profiles:
            return jsonify({'error': 'No connected profiles available for sending messages'}), 400
        
        campaign = {
            'id': f"campaign_{len(mock_campaigns) + 1}",
            'name': data.get('name'),
            'template_category': data.get('template_category'),
            'target_number_category': data.get('target_number_category'),
            'custom_message': data.get('custom_message'),
            'status': 'draft' if not data.get('auto_start', False) else 'running',
            'created_at': datetime.now().isoformat(),
            'auto_start': data.get('auto_start', False),
            'progress': 0,
            'total_recipients': len(active_numbers),
            'sent_count': 0,
            'delivered_count': 0,
            'failed_count': 0,
            'success_rate': 0,
            'created_by': data.get('created_by', 'System'),
            'message_delay': 5,  # From settings
            'max_messages': 100   # From settings
        }
        
        mock_campaigns.append(campaign)
        
        log_activity(f"Campaign '{campaign['name']}' created with {len(active_numbers)} recipients", 'info')
        add_notification("Campaign Created", f"Campaign '{campaign['name']}' has been created", 'success')
        
        # Auto-start if requested
        if data.get('auto_start', False):
            # Start campaign using campaign executor service
            campaign_executor.start_campaign_thread(campaign['id'])
        
        return jsonify({'success': True, 'campaign': campaign})
    except Exception as e:
        log_error(f"Error creating campaign: {str(e)}")
        return jsonify({'error': 'Failed to create campaign'}), 500

@campaigns_bp.route('/<campaign_id>', methods=['PUT'])
def update_campaign(campaign_id):
    """Update a campaign"""
    try:
        campaign = next((c for c in mock_campaigns if c['id'] == campaign_id), None)
        if not campaign:
            return jsonify({'error': 'Campaign not found'}), 404
        
        data = request.get_json()
        
        campaign.update({
            'name': data.get('name', campaign['name']),
            'message': data.get('message', campaign.get('message')),
            'scheduled_at': data.get('scheduled_at', campaign.get('scheduled_at')),
            'end_time': data.get('end_time', campaign.get('end_time')),
            'target_number_category': data.get('target_number_category', campaign.get('target_number_category')),
            'template_id': data.get('template_id', campaign.get('template_id')),
            'message_delay': data.get('message_delay', campaign.get('message_delay', 5)),
            'max_messages': data.get('max_messages', campaign.get('max_messages', 100)),
            'auto_start': data.get('auto_start', campaign.get('auto_start', False))
        })
        
        log_activity(f"Campaign '{campaign['name']}' updated", 'info')
        return jsonify({'success': True, 'campaign': campaign})
    except Exception as e:
        log_error(f"Error updating campaign: {str(e)}")
        return jsonify({'error': 'Failed to update campaign'}), 500

@campaigns_bp.route('/<campaign_id>', methods=['DELETE'])
def delete_campaign(campaign_id):
    """Delete a campaign"""
    try:
        campaign_index = next((i for i, c in enumerate(mock_campaigns) if c['id'] == campaign_id), None)
        if campaign_index is None:
            return jsonify({'error': 'Campaign not found'}), 404
        
        campaign = mock_campaigns.pop(campaign_index)
        
        # Stop campaign thread if running
        campaign_executor.stop_campaign_thread(campaign_id)
        
        log_activity(f"Campaign '{campaign['name']}' deleted", 'warning')
        
        return jsonify({'success': True})
    except Exception as e:
        log_error(f"Error deleting campaign: {str(e)}")
        return jsonify({'error': 'Failed to delete campaign'}), 500

@campaigns_bp.route('/<campaign_id>/pause', methods=['POST'])
def pause_campaign(campaign_id):
    """Pause a campaign"""
    try:
        campaign = next((c for c in mock_campaigns if c['id'] == campaign_id), None)
        if not campaign:
            return jsonify({'error': 'Campaign not found'}), 404
        
        if campaign['status'] != 'running':
            return jsonify({'error': 'Campaign is not running'}), 400
        
        campaign['status'] = 'paused'
        campaign['paused_at'] = datetime.now().isoformat()
        
        log_activity(f"Campaign '{campaign['name']}' paused", 'warning')
        add_notification("Campaign Paused", f"Campaign '{campaign['name']}' has been paused", 'warning')
        
        return jsonify({'success': True, 'campaign': campaign})
    except Exception as e:
        log_error(f"Error pausing campaign: {str(e)}")
        return jsonify({'error': 'Failed to pause campaign'}), 500

@campaigns_bp.route('/<campaign_id>/resume', methods=['POST'])
def resume_campaign(campaign_id):
    """Resume a campaign"""
    try:
        campaign = next((c for c in mock_campaigns if c['id'] == campaign_id), None)
        if not campaign:
            return jsonify({'error': 'Campaign not found'}), 404
        
        if campaign['status'] != 'paused':
            return jsonify({'error': 'Campaign is not paused'}), 400
        
        campaign['status'] = 'running'
        campaign['resumed_at'] = datetime.now().isoformat()
        
        # Restart campaign execution using campaign executor service
        campaign_executor.start_campaign_thread(campaign_id)
        
        log_activity(f"Campaign '{campaign['name']}' resumed", 'info')
        add_notification("Campaign Resumed", f"Campaign '{campaign['name']}' has been resumed", 'success')
        
        return jsonify({'success': True, 'campaign': campaign})
    except Exception as e:
        log_error(f"Error resuming campaign: {str(e)}")
        return jsonify({'error': 'Failed to resume campaign'}), 500

@campaigns_bp.route('/template-categories', methods=['GET'])
def get_template_categories():
    """Get all template categories"""
    try:
        from models.data_store import get_template_categories
        categories = get_template_categories()
        return jsonify({
            'success': True,
            'categories': categories
        })
    except Exception as e:
        log_error(f"Error fetching template categories: {str(e)}")
        return jsonify({'error': 'Failed to fetch template categories'}), 500

@campaigns_bp.route('/logs', methods=['GET'])
def get_campaign_logs():
    """Get campaign execution logs"""
    try:
        from models.data_store import system_logs, error_logs
        
        # Get recent logs (last 100)
        recent_system_logs = system_logs[:100] if system_logs else []
        recent_error_logs = error_logs[:100] if error_logs else []
        
        return jsonify({
            'success': True,
            'system_logs': recent_system_logs,
            'error_logs': recent_error_logs,
            'total_system_logs': len(system_logs) if system_logs else 0,
            'total_error_logs': len(error_logs) if error_logs else 0
        })
    except Exception as e:
        log_error(f"Error fetching campaign logs: {str(e)}")
        return jsonify({'error': 'Failed to fetch campaign logs'}), 500

@campaigns_bp.route('/live-progress', methods=['GET'])
def get_live_progress():
    """Get live progress of running campaigns"""
    try:
        running_campaigns = [c for c in mock_campaigns if c['status'] == 'running']
        
        progress_data = []
        for campaign in running_campaigns:
            progress_data.append({
                'campaign_id': campaign['id'],
                'campaign_name': campaign['name'],
                'progress': campaign['progress'],
                'sent_count': campaign['sent_count'],
                'total_count': campaign['total_recipients'],
                'delivered_count': campaign['delivered_count'],
                'failed_count': campaign['failed_count']
            })
        
        return jsonify(progress_data)
    except Exception as e:
        log_error(f"Error fetching live progress: {str(e)}")
        return jsonify({'error': 'Failed to fetch live progress'}), 500 