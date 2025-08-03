"""
Profiles service for managing WhatsApp profiles and connections
"""
from typing import List, Dict, Any, Optional
from datetime import datetime

from models.data_store import mock_profiles, mock_incoming_messages, log_activity, log_error, add_notification
from services.whatsapp_service import WhatsAppService
from services.settings_service import SettingsService
from utils.time_utils import get_current_timestamp

class ProfilesService:
    """Service for profile management operations"""
    
    def __init__(self):
        self.whatsapp_service = WhatsAppService()
        self.settings_service = SettingsService()
    
    def get_all_profiles(self) -> List[Dict[str, Any]]:
        """Get all profiles with real-time status from WhatsApp API"""
        try:
            # Get existing profiles from our data store
            profiles = mock_profiles.copy()
            
            # Try to get active sessions from WhatsApp API
            try:
                # Check API availability
                if self.whatsapp_service.check_api_availability():
                    # Get active sessions from directory
                    active_session_ids = self.whatsapp_service.get_active_sessions()
                    log_activity(f"Active session IDs from directory: {active_session_ids}")
                    
                    # Check each active session and create profiles if they don't exist
                    for session_id in active_session_ids:
                        # Check if this session already has a profile
                        existing_profile = next((p for p in profiles if p.get('id') == session_id or p.get('session_id') == session_id), None)
                        
                        if not existing_profile:
                            # Create a new profile for this active session
                            self._create_profile_for_session(session_id, profiles)
                        else:
                            # Update existing profile status
                            self._update_profile_status(existing_profile, session_id)
                            
            except Exception as e:
                log_error(f"Error fetching WhatsApp API sessions: {str(e)}")
                # Continue with existing profiles if WhatsApp API is not available
            
            return profiles
            
        except Exception as e:
            log_error(f"Error fetching profiles: {str(e)}")
            return []
    
    def _create_profile_for_session(self, session_id: str, profiles: List[Dict[str, Any]]) -> None:
        """Create a new profile for an active session"""
        try:
            # Get session details
            session_info = self.whatsapp_service.get_session_info(session_id)
            if session_info:
                whatsapp_status = session_info.get('status', 'unknown')
                
                # Create new profile for active session
                new_profile = {
                    'id': session_id,
                    'name': session_id,  # Use session ID as name
                    'phone_number': None,
                    'status': 'connected' if session_info.get('connected') else 'connecting',
                    'created_at': get_current_timestamp(),
                    'last_connected': get_current_timestamp() if session_info.get('connected') else None,
                    'message_count': 0,
                    'qr_code': None,
                    'connection_attempts': 0,
                    'notes': f'Auto-detected active session: {session_id}',
                    'tags': ['auto-detected'],
                    'is_active': True,
                    'proxy_id': None,
                    'session_id': session_id
                }
                
                profiles.append(new_profile)
                mock_profiles.append(new_profile)  # Add to persistent storage
                log_activity(f"Auto-created profile for active session: {session_id}", 'info')
                
        except Exception as e:
            log_error(f"Error creating profile for session {session_id}: {str(e)}")
    
    def _update_profile_status(self, profile: Dict[str, Any], session_id: str) -> None:
        """Update existing profile status based on WhatsApp API"""
        try:
            session_info = self.whatsapp_service.get_session_info(session_id)
            if session_info:
                whatsapp_status = session_info.get('status', 'unknown')
                
                # Update profile status based on WhatsApp API response
                if session_info.get('connected'):
                    profile['status'] = 'connected'
                    if not profile.get('last_connected'):
                        profile['last_connected'] = get_current_timestamp()
                elif session_info.get('connecting'):
                    profile['status'] = 'connecting'
                elif session_info.get('disconnected'):
                    profile['status'] = 'disconnected'
                    
        except Exception as e:
            log_error(f"Error checking status for profile {session_id}: {str(e)}")
    
    def create_profile(self, profile_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Create a new profile"""
        try:
            # Validate required fields
            if not profile_data.get('name'):
                raise ValueError('Manager name is required')
            
            # Check if profile name already exists
            if any(p.get('name') == profile_data.get('name') for p in mock_profiles):
                raise ValueError('Profile name already exists')
            
            profile = {
                'id': profile_data.get('name'),  # Use name as ID for WhatsApp API compatibility
                'name': profile_data.get('name'),
                'phone_number': None,  # Will be detected after QR scan
                'status': 'disconnected',
                'created_at': get_current_timestamp(),
                'last_connected': None,
                'message_count': 0,
                'qr_code': None,
                'connection_attempts': 0,
                'notes': profile_data.get('notes', ''),
                'tags': profile_data.get('tags', []),
                'is_active': profile_data.get('is_active', True),
                'proxy_id': profile_data.get('proxy_id'),
                'session_id': profile_data.get('name')  # Use profile name as session ID
            }
            
            mock_profiles.append(profile)
            
            # Automatically start WhatsApp session for the new profile
            self._start_session_for_profile(profile)
            
            log_activity(f"Profile '{profile['name']}' created", 'info')
            add_notification("Profile Created", f"Profile '{profile['name']}' has been created", 'success')
            
            return profile
            
        except Exception as e:
            log_error(f"Error creating profile: {str(e)}")
            raise
    
    def _start_session_for_profile(self, profile: Dict[str, Any]) -> None:
        """Start WhatsApp session for a profile"""
        try:
            session_response = self.whatsapp_service.start_session(profile['id'])
            if session_response:
                log_activity(f"WhatsApp session started for profile '{profile['name']}'", 'info')
                profile['status'] = 'connecting'
            else:
                log_error(f"Failed to start WhatsApp session for profile '{profile['name']}'")
                
        except Exception as e:
            log_error(f"Error starting WhatsApp session for profile '{profile['name']}': {str(e)}")
    
    def get_profile(self, profile_id: str) -> Optional[Dict[str, Any]]:
        """Get a specific profile"""
        try:
            profile = next((p for p in mock_profiles if p['id'] == profile_id), None)
            return profile
        except Exception as e:
            log_error(f"Error fetching profile: {str(e)}")
            return None
    
    def update_profile(self, profile_id: str, update_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Update a profile"""
        try:
            profile = next((p for p in mock_profiles if p['id'] == profile_id), None)
            if not profile:
                raise ValueError('Profile not found')
            
            # Update profile fields
            profile.update({
                'name': update_data.get('name', profile['name']),
                'phone_number': update_data.get('phone_number', profile['phone_number']),
                'status': update_data.get('status', profile['status']),
                'notes': update_data.get('notes', profile['notes']),
                'tags': update_data.get('tags', profile['tags']),
                'is_active': update_data.get('is_active', profile['is_active'])
            })
            
            log_activity(f"Profile '{profile['name']}' updated", 'info')
            return profile
            
        except Exception as e:
            log_error(f"Error updating profile: {str(e)}")
            raise
    
    def delete_profile(self, profile_id: str) -> bool:
        """Delete a profile and terminate its WhatsApp session"""
        try:
            profile_index = next((i for i, p in enumerate(mock_profiles) if p['id'] == profile_id), None)
            if profile_index is None:
                raise ValueError('Profile not found')
            
            profile = mock_profiles.pop(profile_index)
            session_id = profile.get('session_id', profile_id)
            
            # Clean up WhatsApp session
            self._cleanup_profile_session(profile, session_id)
            
            log_activity(f"Profile '{profile['name']}' deleted successfully", 'warning')
            add_notification("Profile Deleted", f"Profile '{profile['name']}' has been deleted", 'warning')
            
            return True
            
        except Exception as e:
            log_error(f"Error deleting profile: {str(e)}")
            raise
    
    def _cleanup_profile_session(self, profile: Dict[str, Any], session_id: str) -> None:
        """Clean up WhatsApp session for a profile"""
        try:
            log_activity(f"Attempting to terminate WhatsApp session for profile '{profile['name']}' (session_id: {session_id})", 'info')
            
            # Check if session exists and terminate it
            session_status = self.whatsapp_service.get_session_status(session_id)
            if session_status:
                if self.whatsapp_service.terminate_session(session_id):
                    log_activity(f"WhatsApp session terminated successfully for profile '{profile['name']}'", 'info')
                    add_notification("Session Terminated", f"WhatsApp session terminated for {profile['name']}", 'warning')
                else:
                    log_activity(f"Failed to terminate WhatsApp session for profile '{profile['name']}'", 'warning')
            else:
                log_activity(f"WhatsApp session not found for profile '{profile['name']}' (session_id: {session_id})", 'info')
            
            # Clean up session directory
            self.whatsapp_service.cleanup_session_directory(session_id)
            
        except Exception as e:
            log_error(f"Error terminating WhatsApp session for profile '{profile['name']}': {str(e)}")
    
    def connect_profile(self, profile_id: str) -> Dict[str, Any]:
        """Connect a profile to WhatsApp"""
        try:
            profile = next((p for p in mock_profiles if p['id'] == profile_id), None)
            if not profile:
                raise ValueError('Profile not found')
            
            if profile['status'] == 'connected':
                raise ValueError('Profile is already connected')
            
            # Start WhatsApp session
            profile['status'] = 'connecting'
            profile['connection_attempts'] += 1
            
            session_response = self.whatsapp_service.start_session(profile_id)
            
            if session_response and session_response.get('success'):
                log_activity(f"Profile '{profile['name']}' WhatsApp session started", 'info')
                add_notification("Session Started", f"WhatsApp session started for {profile['name']}", 'info')
                
                return {
                    'success': True,
                    'profile': profile,
                    'message': 'WhatsApp session started. QR code will be available shortly.'
                }
            else:
                profile['status'] = 'error'
                error_msg = session_response.get('error', 'Unknown error') if session_response else 'No response'
                log_error(f"Failed to start WhatsApp session for {profile['name']}: {error_msg}")
                raise ValueError(f'Failed to start WhatsApp session: {error_msg}')
                
        except Exception as e:
            log_error(f"Error connecting profile: {str(e)}")
            raise
    
    def get_profile_qr(self, profile_id: str) -> Optional[Dict[str, Any]]:
        """Get QR code for profile connection"""
        try:
            profile = next((p for p in mock_profiles if p['id'] == profile_id), None)
            if not profile:
                raise ValueError('Profile not found')
            
            if profile['status'] == 'connected':
                raise ValueError('Profile is already connected')
            
            # Get QR code from WhatsApp API
            qr_code = self.whatsapp_service.get_qr_code(profile_id)
            
            if qr_code:
                return {
                    'success': True,
                    'qr_code': qr_code,
                    'status': profile['status']
                }
            else:
                return {
                    'success': False,
                    'message': 'QR code not ready yet. Please wait...',
                    'status': profile['status']
                }
                
        except Exception as e:
            log_error(f"Error getting QR code: {str(e)}")
            raise
    
    def get_profile_status(self, profile_id: str) -> Optional[Dict[str, Any]]:
        """Get profile connection status"""
        try:
            profile = next((p for p in mock_profiles if p['id'] == profile_id), None)
            if not profile:
                raise ValueError('Profile not found')
            
            # Get status from WhatsApp API
            session_info = self.whatsapp_service.get_session_info(profile_id)
            
            if session_info:
                # Update profile status based on WhatsApp API response
                self._update_profile_status_from_session(profile, session_info)
                
                return {
                    'success': True,
                    'status': profile['status'],
                    'whatsapp_status': session_info.get('status'),
                    'whatsapp_response': session_info.get('raw_response'),
                    'last_connected': profile.get('last_connected'),
                    'connection_attempts': profile.get('connection_attempts', 0)
                }
            else:
                # If WhatsApp API is not available, return current status
                return {
                    'success': True,
                    'status': profile['status'],
                    'last_connected': profile.get('last_connected'),
                    'connection_attempts': profile.get('connection_attempts', 0)
                }
                
        except Exception as e:
            log_error(f"Error checking profile status: {str(e)}")
            raise
    
    def _update_profile_status_from_session(self, profile: Dict[str, Any], session_info: Dict[str, Any]) -> None:
        """Update profile status based on session info"""
        try:
            whatsapp_status = session_info.get('status', 'unknown')
            whatsapp_message = session_info.get('raw_response', {}).get('message', '')
            
            if session_info.get('connected'):
                if profile['status'] != 'connected':
                    profile['status'] = 'connected'
                    profile['last_connected'] = get_current_timestamp()
                    profile['qr_code'] = None
                    log_activity(f"Profile '{profile['name']}' connected successfully", 'success')
                    add_notification("Connected", f"Profile '{profile['name']}' is now connected to WhatsApp", 'success')
            elif session_info.get('connecting'):
                profile['status'] = 'connecting'
            elif session_info.get('disconnected'):
                profile['status'] = 'disconnected'
            elif session_info.get('raw_response', {}).get('success') == False:
                if whatsapp_message == 'session_not_found':
                    profile['status'] = 'disconnected'
                    profile['qr_code'] = None
                    log_activity(f"Profile '{profile['name']}' session not found - marked as disconnected", 'warning')
                elif whatsapp_message == 'session_not_connected':
                    if profile['status'] == 'connected':
                        profile['status'] = 'disconnected'
                        profile['qr_code'] = None
                        log_activity(f"Profile '{profile['name']}' disconnected from phone", 'warning')
                    elif profile['status'] == 'connecting':
                        log_activity(f"Profile '{profile['name']}' waiting for QR code scan", 'info')
                    else:
                        profile['status'] = 'disconnected'
                        profile['qr_code'] = None
                        log_activity(f"Profile '{profile['name']}' session not connected", 'warning')
                else:
                    profile['status'] = 'disconnected'
                    profile['qr_code'] = None
                    log_activity(f"Profile '{profile['name']}' WhatsApp API error: {whatsapp_message}", 'error')
                    
        except Exception as e:
            log_error(f"Error updating profile status: {str(e)}")
    
    def disconnect_profile(self, profile_id: str) -> bool:
        """Disconnect a profile"""
        try:
            profile = next((p for p in mock_profiles if p['id'] == profile_id), None)
            if not profile:
                raise ValueError('Profile not found')
            
            if profile['status'] != 'connected':
                raise ValueError('Profile is not connected')
            
            # Disconnect from WhatsApp API
            if self.whatsapp_service.terminate_session(profile_id):
                profile['status'] = 'disconnected'
                profile['qr_code'] = None
                
                log_activity(f"Profile '{profile['name']}' disconnected", 'warning')
                add_notification("Profile Disconnected", f"Profile '{profile['name']}' has been disconnected", 'warning')
                
                return True
            else:
                log_error(f"Failed to terminate WhatsApp session for {profile['name']}")
                raise ValueError('Failed to disconnect profile')
                
        except Exception as e:
            log_error(f"Error disconnecting profile: {str(e)}")
            raise
    
    def force_disconnect_profile(self, profile_id: str) -> Dict[str, Any]:
        """Force disconnect a profile and clean up its session"""
        try:
            profile = next((p for p in mock_profiles if p['id'] == profile_id), None)
            if not profile:
                raise ValueError('Profile not found')
            
            # Update profile status
            old_status = profile['status']
            profile['status'] = 'disconnected'
            profile['qr_code'] = None
            profile['last_connected'] = None
            
            # Try to terminate session in WhatsApp API
            session_id = profile.get('session_id', profile_id)
            self.whatsapp_service.terminate_session(session_id)
            self.whatsapp_service.cleanup_session_directory(session_id)
            
            log_activity(f"Profile '{profile['name']}' force disconnected (was: {old_status})", 'warning')
            add_notification("Disconnected", f"Profile '{profile['name']}' has been disconnected", 'warning')
            
            return {
                'success': True,
                'message': 'Profile disconnected successfully',
                'profile': profile
            }
            
        except Exception as e:
            log_error(f"Error force disconnecting profile: {str(e)}")
            raise
    
    def cleanup_all_sessions(self) -> bool:
        """Clean up all inactive sessions to prevent memory leaks"""
        try:
            # First terminate inactive sessions
            if self.whatsapp_service.cleanup_inactive_sessions():
                # Then terminate all sessions if needed
                if self.whatsapp_service.terminate_all_sessions():
                    log_activity("All WhatsApp sessions terminated", 'info')
                    add_notification("Sessions Cleaned", "All WhatsApp sessions have been terminated to prevent memory leaks", 'info')
                    
                    # Reset all profile statuses
                    for profile in mock_profiles:
                        if profile['status'] in ['connecting', 'connected']:
                            profile['status'] = 'disconnected'
                            profile['qr_code'] = None
                    
                    return True
                else:
                    log_error("Failed to terminate all sessions")
                    return False
            else:
                log_error("Failed to cleanup inactive sessions")
                return False
                
        except Exception as e:
            log_error(f"Error during session cleanup: {str(e)}")
            return False
    
    def get_dashboard_stats(self) -> Dict[str, Any]:
        """Get real-time dashboard statistics"""
        try:
            # Get current profiles with real-time status
            profiles = self.get_all_profiles()
            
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
                'last_updated': get_current_timestamp(),
                'profiles': {
                    'active': connected_profiles,
                    'total': total_profiles,
                    'connecting': connecting_profiles,
                    'disconnected': disconnected_profiles
                }
            }
            
            return stats
            
        except Exception as e:
            log_error(f"Error fetching dashboard stats: {str(e)}")
            return {}
    
    def send_message(self, profile_id: str, message_data: Dict[str, Any]) -> Dict[str, Any]:
        """Send message from a profile"""
        try:
            profile = next((p for p in mock_profiles if p['id'] == profile_id), None)
            if not profile:
                raise ValueError('Profile not found')
            
            if profile['status'] != 'connected':
                raise ValueError('Profile is not connected')
            
            if not message_data.get('message') or not message_data.get('to'):
                raise ValueError('Message and recipient are required')
            
            # Simulate message sending
            message = {
                'id': f"msg_{len(mock_incoming_messages) + 1}",
                'from': profile['phone_number'],
                'to': message_data.get('to'),
                'message': message_data.get('message'),
                'type': 'outgoing',
                'status': 'sent',
                'timestamp': get_current_timestamp(),
                'profile_id': profile_id
            }
            
            mock_incoming_messages.append(message)
            profile['message_count'] += 1
            
            log_activity(f"Message sent from '{profile['name']}' to {message_data.get('to')}", 'info')
            
            return message
            
        except Exception as e:
            log_error(f"Error sending message: {str(e)}")
            raise
    
    def process_webhook(self, webhook_data: Dict[str, Any]) -> bool:
        """Process webhook status updates from WhatsApp API"""
        try:
            # WhatsApp API sends: { sessionId, dataType, data }
            if webhook_data and 'sessionId' in webhook_data and 'dataType' in webhook_data:
                session_id = webhook_data['sessionId']
                data_type = webhook_data['dataType']
                
                # Find the profile with this session ID
                profile = next((p for p in mock_profiles if p['id'] == session_id), None)
                
                if profile:
                    old_status = profile['status']
                    
                    # Update profile status based on webhook data type
                    if data_type == 'authenticated':
                        profile['status'] = 'connected'
                        profile['last_connected'] = get_current_timestamp()
                        profile['qr_code'] = None
                        log_activity(f"Webhook: Profile '{profile['name']}' authenticated successfully", 'success')
                        add_notification("Connected", f"Profile '{profile['name']}' is now connected to WhatsApp", 'success')
                    elif data_type == 'disconnected':
                        profile['status'] = 'disconnected'
                        profile['qr_code'] = None
                        profile['last_connected'] = None
                        log_activity(f"Webhook: Profile '{profile['name']}' disconnected", 'warning')
                        add_notification("Disconnected", f"Profile '{profile['name']}' disconnected from WhatsApp", 'warning')
                    elif data_type == 'qr':
                        profile['status'] = 'connecting'
                        profile['qr_code'] = None
                        log_activity(f"Webhook: Profile '{profile['name']}' QR code requested", 'info')
                    elif data_type == 'loading_screen':
                        # Keep status as connecting during loading
                        if profile['status'] != 'connected':
                            profile['status'] = 'connecting'
                        log_activity(f"Webhook: Profile '{profile['name']}' loading screen", 'info')
                    elif data_type == 'ready':
                        profile['status'] = 'connected'
                        profile['last_connected'] = get_current_timestamp()
                        profile['qr_code'] = None
                        log_activity(f"Webhook: Profile '{profile['name']}' ready", 'success')
                        add_notification("Connected", f"Profile '{profile['name']}' is now ready", 'success')
                    
                    log_activity(f"Profile {session_id} status updated from {old_status} to {profile['status']} via webhook ({data_type})", 'info')
                    
                    return True
                else:
                    log_activity(f"Webhook received for unknown session: {session_id}", 'warning')
                    return False
            else:
                log_activity("Invalid webhook data received", 'warning')
                return False
                
        except Exception as e:
            log_error(f"Error processing webhook: {str(e)}")
            return False 