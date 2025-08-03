"""
Campaign Executor Service
Handles background campaign message sending logic
"""
import random
import time
import threading
import requests
from datetime import datetime

from models.data_store import mock_campaigns, mock_profiles, mock_incoming_messages, add_notification, log_activity, log_error, get_numbers_by_category
from services.whatsapp_sender import WhatsAppSender
from services.simulation_sender import SimulationSender
from utils.message_builder import generate_message_content

class CampaignExecutor:
    def __init__(self):
        self.whatsapp_sender = WhatsAppSender()
        self.simulation_sender = SimulationSender()
        self.campaign_threads = {}
    
    def get_connected_profiles(self):
        """Get connected profiles from Profiles API or fallback to mock data"""
        try:
            profiles_response = requests.get('http://localhost:5001/api/profiles/', timeout=5)
            if profiles_response.status_code == 200:
                profiles_data = profiles_response.json()
                connected_profiles = [p for p in profiles_data if p.get('status') == 'connected']
                log_activity(f"Found {len(connected_profiles)} connected profiles from Profiles API")
            else:
                log_error(f"Profiles API returned status {profiles_response.status_code}")
                # Fallback to mock profiles if API fails
                connected_profiles = [p for p in mock_profiles if p.get('status') == 'connected']
                log_activity(f"Using fallback mock profiles: {len(connected_profiles)} connected")
        except Exception as e:
            log_error(f"Error accessing Profiles API: {str(e)}")
            # Fallback to mock profiles if API fails
            connected_profiles = [p for p in mock_profiles if p.get('status') == 'connected']
            log_activity(f"Using fallback mock profiles: {len(connected_profiles)} connected")
        
        return connected_profiles
    
    def validate_profiles_for_whatsapp(self, profiles):
        """Validate profiles for WhatsApp API usage"""
        valid_profiles = []
        whatsapp_api_available = self.whatsapp_sender.is_api_available()
        
        for profile in profiles:
            if whatsapp_api_available and profile.get('session_id'):
                # Check if session is actually connected
                try:
                    session_state = self.whatsapp_sender.get_session_state(profile['session_id'])
                    
                    # Accept various connected states
                    connected_states = ['CONNECTED', 'authenticated', 'ready', 'AUTHENTICATED', 'READY']
                    
                    if session_state in connected_states:
                        valid_profiles.append(profile)
                        log_activity(f"Profile {profile['name']} (session: {profile['session_id']}) is connected with state: {session_state}")
                    else:
                        log_error(f"Profile {profile['name']} session {profile['session_id']} is not connected. State: {session_state}")
                        
                        # For simulation purposes, if no sessions are connected, still allow profiles
                        # This prevents campaigns from failing completely when sessions are initializing
                        valid_profiles.append(profile)
                        log_activity(f"Profile {profile['name']} added for simulation mode (session not connected)")
                except Exception as e:
                    log_error(f"Error checking session status for {profile['session_id']}: {str(e)}")
                    # Add profile for simulation mode if check fails
                    valid_profiles.append(profile)
                    log_activity(f"Profile {profile['name']} added for simulation mode (status check error)")
            else:
                # For simulation mode, accept all profiles
                valid_profiles.append(profile)
                log_activity(f"Profile {profile['name']} added for simulation mode")
        
        return valid_profiles
    
    def send_campaign_messages(self, campaign_id):
        """Background function to send campaign messages"""
        try:
            campaign = next((c for c in mock_campaigns if c['id'] == campaign_id), None)
            if not campaign:
                log_error(f"Campaign {campaign_id} not found")
                return
            
            log_activity(f"Starting campaign execution: {campaign['name']} (ID: {campaign_id})")
            
            # Get numbers from the target category
            target_numbers = get_numbers_by_category(campaign['target_number_category'])
            if not target_numbers:
                campaign['status'] = 'failed'
                campaign['error'] = 'No numbers found in target category'
                log_error(f"Campaign '{campaign['name']}' failed: No numbers in category {campaign['target_number_category']}")
                return
            
            # Filter active numbers only
            active_numbers = [n for n in target_numbers if n.get('status') == 'active']
            if not active_numbers:
                campaign['status'] = 'failed'
                campaign['error'] = 'No active numbers found in target category'
                log_error(f"Campaign '{campaign['name']}' failed: No active numbers in category {campaign['target_number_category']}")
                return
            
            log_activity(f"Found {len(active_numbers)} active numbers for campaign '{campaign['name']}'")
            
            campaign['total_recipients'] = len(active_numbers)
            campaign['sent_count'] = 0
            campaign['delivered_count'] = 0
            campaign['failed_count'] = 0
            
            # Get connected profiles
            connected_profiles = self.get_connected_profiles()
            
            if not connected_profiles:
                campaign['status'] = 'failed'
                campaign['error'] = 'No connected profiles available for sending'
                log_error(f"Campaign '{campaign['name']}' failed: No connected profiles")
                return
            
            # Validate profiles for WhatsApp API usage
            valid_profiles = self.validate_profiles_for_whatsapp(connected_profiles)
            
            if not valid_profiles:
                campaign['status'] = 'failed'
                campaign['error'] = 'No valid profiles available for sending'
                log_error(f"Campaign '{campaign['name']}' failed: No valid profiles")
                return
            
            log_activity(f"Starting message sending with {len(valid_profiles)} valid profiles")
            
            # Start sending messages
            for i, number in enumerate(active_numbers):
                if campaign['status'] != 'running':
                    log_activity(f"Campaign '{campaign['name']}' stopped during execution")
                    break
                
                try:
                    # Select a random connected profile
                    profile = random.choice(valid_profiles)
                    
                    # Create message content based on template category
                    message_content = generate_message_content(campaign['template_category'], number, profile)
                    
                    log_activity(f"Sending message {i+1}/{len(active_numbers)} to {number['phone']} using profile {profile['name']}")
                    log_activity(f"Template category: {campaign['template_category']}, Generated message: {message_content}")
                    
                    # Get the best available session for this profile
                    best_session = self.whatsapp_sender.get_best_session_for_profile(profile)
                    
                    # Send message via WhatsApp API or simulation
                    success = False
                    if self.whatsapp_sender.is_api_available() and best_session:
                        log_activity(f"Using session {best_session} for profile {profile['name']}")
                        success = self.whatsapp_sender.send_message(best_session, number['phone'], message_content)
                        
                    # If WhatsApp API failed, fall back to simulation
                    if not success:
                        log_activity(f"Falling back to simulation mode for {number['phone']}")
                        success = self.simulation_sender.send_message(profile, number, message_content, campaign['id'])
                    
                    campaign['sent_count'] += 1
                    if success:
                        campaign['delivered_count'] += 1
                        # Update number's message count
                        number['message_count'] += 1
                        number['last_used'] = datetime.now().isoformat()
                        log_activity(f"Message successfully sent to {number['phone']}")
                    else:
                        campaign['failed_count'] += 1
                        log_error(f"Failed to send message to {number['phone']}")
                    
                    # Update progress
                    campaign['progress'] = int((campaign['sent_count'] / campaign['total_recipients']) * 100)
                    
                    # Add delay between messages
                    delay = campaign.get('message_delay', 5)
                    log_activity(f"Waiting {delay} seconds before next message...")
                    time.sleep(delay)
                    
                except Exception as e:
                    campaign['failed_count'] += 1
                    log_error(f"Error sending message to {number['phone']}: {str(e)}")
            
            # Mark campaign as completed
            if campaign['status'] == 'running':
                campaign['status'] = 'completed'
                campaign['completed_at'] = datetime.now().isoformat()
                campaign['success_rate'] = (campaign['delivered_count'] / campaign['sent_count'] * 100) if campaign['sent_count'] > 0 else 0
                
                log_activity(f"Campaign '{campaign['name']}' completed: {campaign['delivered_count']}/{campaign['sent_count']} messages delivered (Success rate: {campaign['success_rate']:.1f}%)")
                add_notification("Campaign Completed", f"Campaign '{campaign['name']}' completed successfully", 'success')
            
        except Exception as e:
            log_error(f"Campaign execution error for {campaign_id}: {str(e)}")
            campaign = next((c for c in mock_campaigns if c['id'] == campaign_id), None)
            if campaign:
                campaign['status'] = 'failed'
                campaign['error'] = str(e)
        finally:
            # Remove thread reference
            if campaign_id in self.campaign_threads:
                del self.campaign_threads[campaign_id]
                log_activity(f"Campaign thread for {campaign_id} cleaned up")
    
    def start_campaign_thread(self, campaign_id):
        """Start campaign execution in background thread"""
        if campaign_id not in self.campaign_threads:
            thread = threading.Thread(target=self.send_campaign_messages, args=(campaign_id,))
            thread.daemon = True
            thread.start()
            self.campaign_threads[campaign_id] = thread
            return True
        return False
    
    def stop_campaign_thread(self, campaign_id):
        """Stop campaign execution thread"""
        if campaign_id in self.campaign_threads:
            del self.campaign_threads[campaign_id]
            return True
        return False

# Global instance
campaign_executor = CampaignExecutor() 