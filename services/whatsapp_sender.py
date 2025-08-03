"""
WhatsApp Sender Service
Handles WhatsApp API communication for sending messages
"""
import os
import requests
from datetime import datetime

from models.data_store import mock_incoming_messages, log_activity, log_error

class WhatsAppSender:
    def __init__(self):
        self.api_base_url = "http://localhost:3000"
        self.api_key = "default_key_123"
    
    def is_api_available(self):
        """Check if WhatsApp API is available"""
        try:
            response = requests.get(f"{self.api_base_url}/ping", timeout=5)
            available = response.status_code == 200
            if available:
                log_activity(f"WhatsApp API is available at {self.api_base_url}")
            else:
                log_error(f"WhatsApp API ping failed with status {response.status_code}")
            return available
        except Exception as e:
            log_error(f"WhatsApp API ping failed: {str(e)}")
            return False
    
    def get_active_sessions(self):
        """Get all active sessions from WhatsApp API"""
        try:
            headers = {"x-api-key": self.api_key}
            
            # Get all sessions from the sessions directory
            sessions_dir = "/Users/bugra/Desktop/whatsappbot/whatsapp-api/sessions"
            active_sessions = []
            
            if os.path.exists(sessions_dir):
                for item in os.listdir(sessions_dir):
                    if item.startswith("session-"):
                        session_id = item.replace("session-", "")
                        
                        # Check if session is connected
                        try:
                            response = requests.get(f"{self.api_base_url}/session/status/{session_id}", headers=headers, timeout=5)
                            if response.status_code == 200:
                                data = response.json()
                                if data.get('success'):
                                    active_sessions.append({
                                        'session_id': session_id,
                                        'status': 'connected',
                                        'state': data.get('state', 'CONNECTED')
                                    })
                                    log_activity(f"Active session found: {session_id} - {data.get('state', 'CONNECTED')}")
                                else:
                                    log_activity(f"Session {session_id} exists but not connected: {data.get('message')}")
                            else:
                                log_error(f"Failed to check session {session_id}: HTTP {response.status_code}")
                        except Exception as e:
                            log_error(f"Error checking session {session_id}: {str(e)}")
            
            log_activity(f"Found {len(active_sessions)} active sessions")
            return active_sessions
            
        except Exception as e:
            log_error(f"Error getting active sessions: {str(e)}")
            return []
    
    def get_session_state(self, session_id):
        """Get the state of a specific session"""
        try:
            headers = {"x-api-key": self.api_key}
            response = requests.get(f"{self.api_base_url}/session/status/{session_id}", headers=headers, timeout=5)
            
            if response.status_code == 200:
                data = response.json()
                log_activity(f"Session status response for {session_id}: {data}")
                
                # Handle different response formats
                if data.get('success') and data.get('state'):
                    return data.get('state')
                elif data.get('state'):
                    return data.get('state')
                elif not data.get('success') and data.get('message') == 'session_not_connected':
                    return 'not_connected'
                elif not data.get('success') and data.get('message') == 'session_not_found':
                    return 'not_found'
                else:
                    return 'unknown'
            else:
                log_error(f"Failed to check session status for {session_id}: HTTP {response.status_code}")
                return 'error'
                
        except Exception as e:
            log_error(f"Error checking session status for {session_id}: {str(e)}")
            return 'error'
    
    def get_best_session_for_profile(self, profile):
        """Get the best available session for a profile"""
        try:
            # First, check if profile has a specific session_id
            if profile.get('session_id'):
                session_state = self.get_session_state(profile['session_id'])
                if session_state in ['CONNECTED', 'authenticated', 'ready', 'AUTHENTICATED', 'READY']:
                    log_activity(f"Using profile's specific session: {profile['session_id']}")
                    return profile['session_id']
            
            # If profile's session is not available, find any active session
            active_sessions = self.get_active_sessions()
            if active_sessions:
                best_session = active_sessions[0]['session_id']
                log_activity(f"Using best available session: {best_session}")
                return best_session
            
            log_error(f"No active sessions available for profile {profile['name']}")
            return None
            
        except Exception as e:
            log_error(f"Error getting best session for profile {profile['name']}: {str(e)}")
            return None
    
    def send_message(self, session_id, phone_number, message_content):
        """Send message via WhatsApp API"""
        try:
            # Format phone number for WhatsApp (add @c.us suffix if not present)
            if not phone_number.endswith('@c.us'):
                chat_id = f"{phone_number}@c.us"
            else:
                chat_id = phone_number
            
            # Prepare request data according to WhatsApp API format
            payload = {
                "chatId": chat_id,
                "contentType": "string",
                "content": message_content,
                "options": {}
            }
            
            # Send request to WhatsApp API
            url = f"{self.api_base_url}/client/sendMessage/{session_id}"
            headers = {
                "Content-Type": "application/json",
                "x-api-key": self.api_key
            }
            
            log_activity(f"Attempting to send WhatsApp message to {phone_number} via session {session_id}")
            log_activity(f"Request URL: {url}")
            log_activity(f"Request payload: {payload}")
            
            response = requests.post(url, json=payload, headers=headers, timeout=30)
            
            log_activity(f"WhatsApp API response status: {response.status_code}")
            log_activity(f"WhatsApp API response text: {response.text}")
            
            if response.status_code == 200:
                result = response.json()
                log_activity(f"WhatsApp API response: {result}")
                
                # Check for success or specific error patterns
                if result.get('success'):
                    log_activity(f"Message sent successfully via WhatsApp API to {phone_number}")
                    
                    # Create message record for successful send
                    message = {
                        'id': f"msg_{len(mock_incoming_messages) + 1}",
                        'from': session_id,
                        'to': phone_number,
                        'message': message_content,
                        'type': 'outgoing',
                        'status': 'sent',
                        'timestamp': datetime.now().isoformat(),
                        'profile_id': session_id,
                        'sent_via': 'whatsapp_api'
                    }
                    mock_incoming_messages.append(message)
                    
                    return True
                else:
                    error_msg = result.get('error', result.get('message', 'Unknown error'))
                    log_error(f"WhatsApp API error: {error_msg}")
                    log_error(f"Full API response: {result}")
                    
                    # Check if this is a session error that should fall back to simulation
                    session_errors = ['session_not_found', 'session_not_connected', 'Session not found', 'Session not ready']
                    if any(err in error_msg for err in session_errors):
                        log_activity(f"Session error detected, will fall back to simulation for {phone_number}")
                        return False  # This will trigger simulation mode
                    
                    # Check if this is a response parsing error but message might have been sent
                    if 'serialize' in error_msg or 'Evaluation failed' in error_msg:
                        log_activity(f"Response parsing error detected, but message might have been sent to {phone_number}")
                        log_activity(f"Treating as successful send despite API error")
                        
                        # Create message record for successful send despite API error
                        message = {
                            'id': f"msg_{len(mock_incoming_messages) + 1}",
                            'from': session_id,
                            'to': phone_number,
                            'message': message_content,
                            'type': 'outgoing',
                            'status': 'sent',
                            'timestamp': datetime.now().isoformat(),
                            'profile_id': session_id,
                            'sent_via': 'whatsapp_api'
                        }
                        mock_incoming_messages.append(message)
                        
                        return True  # Treat as successful despite API error
                    
                    return False
            elif response.status_code == 404:
                log_error(f"WhatsApp API endpoint not found (404) - likely session validation failed")
                log_error(f"Response text: {response.text}")
                
                # Check response for session errors
                try:
                    error_response = response.json()
                    if error_response.get('error') in ['session_not_found', 'session_not_connected']:
                        log_activity(f"Session validation failed for {session_id}, will use simulation mode")
                        return False  # This will trigger simulation mode
                except:
                    pass
                
                return False
            else:
                log_error(f"WhatsApp API HTTP error: {response.status_code}")
                log_error(f"Response text: {response.text}")
                return False
                
        except requests.exceptions.Timeout as e:
            log_error(f"WhatsApp API timeout error: {str(e)}")
            return False
        except requests.exceptions.ConnectionError as e:
            log_error(f"WhatsApp API connection error: {str(e)}")
            return False
        except requests.exceptions.RequestException as e:
            log_error(f"WhatsApp API request error: {str(e)}")
            return False
        except Exception as e:
            log_error(f"Unexpected error sending message via WhatsApp API: {str(e)}")
            return False

# Global instance
whatsapp_sender = WhatsAppSender() 