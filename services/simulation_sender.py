"""
Simulation Sender Service
Handles fallback simulation message sending when WhatsApp API is not available
"""
import random
from datetime import datetime

from models.data_store import mock_incoming_messages, log_activity, log_error

class SimulationSender:
    def __init__(self):
        self.success_rate = 0.85  # 85% success rate for simulation
    
    def send_message(self, profile, number, message_content, campaign_id=None):
        """Send message via simulation (fallback when WhatsApp API is not available)"""
        try:
            # Simulate message sending with configurable success rate
            success = random.random() < self.success_rate
            
            # Create message record
            message = {
                'id': f"msg_{len(mock_incoming_messages) + 1}",
                'from': profile['phone_number'],
                'to': number['phone'],
                'message': message_content,
                'type': 'outgoing',
                'status': 'delivered' if success else 'failed',
                'timestamp': datetime.now().isoformat(),
                'profile_id': profile['id'],
                'campaign_id': campaign_id,
                'sent_via': 'simulation'
            }
            
            mock_incoming_messages.append(message)
            profile['message_count'] += 1
            
            log_activity(f"Message sent via simulation from '{profile['name']}' to {number['phone']}: {'Success' if success else 'Failed'}")
            
            return success
            
        except Exception as e:
            log_error(f"Error sending message via simulation: {str(e)}")
            return False
    
    def set_success_rate(self, rate):
        """Set the success rate for simulation (0.0 to 1.0)"""
        if 0.0 <= rate <= 1.0:
            self.success_rate = rate
            log_activity(f"Simulation success rate set to {rate * 100}%")
        else:
            log_error(f"Invalid success rate: {rate}. Must be between 0.0 and 1.0")

# Global instance
simulation_sender = SimulationSender() 