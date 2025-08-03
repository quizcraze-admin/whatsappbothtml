"""
WhatsApp API service for managing sessions and connections
"""
import os
import shutil
from typing import Optional, Dict, Any, List
from datetime import datetime

from utils.http_utils import whatsapp_client
from utils.time_utils import get_current_timestamp
from models.data_store import log_activity, log_error

class WhatsAppService:
    """Service for WhatsApp API operations"""
    
    def __init__(self):
        self.sessions_dir = "/Users/bugra/Desktop/whatsappbot/whatsapp-api/sessions"
    
    def get_active_sessions(self) -> List[str]:
        """Get list of active session IDs from sessions directory"""
        active_sessions = []
        
        try:
            if os.path.exists(self.sessions_dir):
                for file in os.listdir(self.sessions_dir):
                    if file.startswith('session-'):
                        session_id = file.replace('session-', '')
                        active_sessions.append(session_id)
                        log_activity(f"Found session directory: {session_id}")
        except Exception as e:
            log_error(f"Error reading sessions directory: {str(e)}")
        
        return active_sessions
    
    def check_api_availability(self) -> bool:
        """Check if WhatsApp API is available"""
        try:
            response = whatsapp_client.get("/ping")
            if response:
                log_activity("WhatsApp API is available")
                return True
            else:
                log_activity("WhatsApp API is not responding")
                return False
        except Exception as e:
            log_error(f"WhatsApp API not available: {str(e)}")
            return False
    
    def get_session_status(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Get status of a specific session"""
        try:
            response = whatsapp_client.get(f"/session/status/{session_id}")
            if response:
                log_activity(f"Session status for {session_id}: {response}")
                return response
            return None
        except Exception as e:
            log_error(f"Error getting session status for {session_id}: {str(e)}")
            return None
    
    def start_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Start a new WhatsApp session"""
        try:
            # Clean up inactive sessions first
            self.cleanup_inactive_sessions()
            
            # Check if session already exists and terminate it
            existing_status = self.get_session_status(session_id)
            if existing_status:
                log_activity(f"Terminating existing session for {session_id}")
                self.terminate_session(session_id)
                import time
                time.sleep(2)  # Wait for cleanup
            
            # Start new session
            log_activity(f"Starting WhatsApp session for {session_id}")
            response = whatsapp_client.get(f"/session/start/{session_id}")
            
            if response and response.get('success'):
                log_activity(f"Session started successfully for {session_id}")
                return response
            else:
                error_msg = response.get('error', 'Unknown error') if response else 'No response'
                log_error(f"Failed to start session for {session_id}: {error_msg}")
                return None
                
        except Exception as e:
            log_error(f"Error starting session for {session_id}: {str(e)}")
            return None
    
    def terminate_session(self, session_id: str) -> bool:
        """Terminate a WhatsApp session"""
        try:
            response = whatsapp_client.get(f"/session/terminate/{session_id}")
            if response:
                log_activity(f"Session terminated successfully for {session_id}")
                return True
            else:
                log_error(f"Failed to terminate session for {session_id}")
                return False
        except Exception as e:
            log_error(f"Error terminating session for {session_id}: {str(e)}")
            return False
    
    def cleanup_inactive_sessions(self) -> bool:
        """Clean up inactive sessions to prevent memory leaks"""
        try:
            response = whatsapp_client.get("/session/terminateInactive")
            if response:
                log_activity("Inactive sessions cleaned up successfully")
                return True
            else:
                log_error("Failed to cleanup inactive sessions")
                return False
        except Exception as e:
            log_error(f"Error cleaning up inactive sessions: {str(e)}")
            return False
    
    def terminate_all_sessions(self) -> bool:
        """Terminate all WhatsApp sessions"""
        try:
            response = whatsapp_client.get("/session/terminateAll")
            if response:
                log_activity("All sessions terminated successfully")
                return True
            else:
                log_error("Failed to terminate all sessions")
                return False
        except Exception as e:
            log_error(f"Error terminating all sessions: {str(e)}")
            return False
    
    def get_qr_code(self, session_id: str) -> Optional[str]:
        """Get QR code for session"""
        try:
            response = whatsapp_client.get(f"/session/qr/{session_id}")
            
            if response and response.get('success') and response.get('qr'):
                from utils.qr_utils import generate_qr_base64
                qr_text = response['qr']
                qr_base64 = generate_qr_base64(qr_text)
                return qr_base64
            else:
                log_activity(f"QR code not ready for {session_id}: {response.get('message', 'Unknown')}")
                return None
                
        except Exception as e:
            log_error(f"Error getting QR code for {session_id}: {str(e)}")
            return None
    
    def cleanup_session_directory(self, session_id: str) -> bool:
        """Clean up session directory from filesystem"""
        try:
            session_folder = f"{self.sessions_dir}/session-{session_id}"
            if os.path.exists(session_folder):
                shutil.rmtree(session_folder)
                log_activity(f"Session directory removed: {session_folder}")
                return True
            return True  # Directory doesn't exist, consider it cleaned
        except Exception as e:
            log_error(f"Error removing session directory for {session_id}: {str(e)}")
            return False
    
    def get_session_info(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Get comprehensive session information"""
        try:
            status = self.get_session_status(session_id)
            if not status:
                return None
            
            # Determine connection status
            whatsapp_status = status.get('state') or status.get('status')
            
            session_info = {
                'session_id': session_id,
                'status': whatsapp_status,
                'connected': whatsapp_status in ['CONNECTED', 'connected', 'READY', 'ready'],
                'connecting': whatsapp_status in ['QRCODE', 'qr', 'STARTING', 'starting'],
                'disconnected': whatsapp_status in ['DISCONNECTED', 'disconnected'],
                'last_checked': get_current_timestamp(),
                'raw_response': status
            }
            
            return session_info
            
        except Exception as e:
            log_error(f"Error getting session info for {session_id}: {str(e)}")
            return None 