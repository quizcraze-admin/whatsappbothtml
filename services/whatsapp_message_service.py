"""
WhatsApp Message Service
Handles real-time message processing from WhatsApp API
"""
import requests
import json
import os
from datetime import datetime
from models.data_store import mock_incoming_messages, log_error, log_activity

class WhatsAppMessageService:
    def __init__(self):
        self.whatsapp_api_base_url = "http://localhost:3000"
        self.api_key = os.getenv('API_KEY', 'default_key_123')
    
    def process_incoming_message(self, session_id, message_data):
        """
        Process incoming message from WhatsApp API and add to our data store
        
        Args:
            session_id (str): The session ID for the profile
            message_data (dict): Raw message data from WhatsApp API
        """
        try:
            # Handle different message data formats from WhatsApp API
            if isinstance(message_data, dict):
                # Extract message information from the terminal log format
                # From the terminal log, we can see the structure:
                # lastMessage: Message { body: 'fafafaf', from: '905382528447@c.us', timestamp: 1753169464 }
                
                # Try to get message ID
                message_id = None
                if 'id' in message_data:
                    if isinstance(message_data['id'], dict):
                        message_id = message_data['id'].get('_serialized', f"msg_{datetime.now().timestamp()}")
                    else:
                        message_id = str(message_data['id'])
                else:
                    message_id = f"msg_{datetime.now().timestamp()}"
                
                # Get phone number and extract from WhatsApp format
                from_phone = message_data.get('from', '')
                if '@' in from_phone:
                    phone_number = from_phone.split('@')[0]
                else:
                    phone_number = from_phone
                
                # Get message body - handle different message formats
                body = message_data.get('body', '')
                
                # If body is empty, try to get from _data
                if not body and '_data' in message_data:
                    body = message_data['_data'].get('body', '')
                
                # Handle ciphertext messages (encrypted messages)
                message_type = message_data.get('type', 'text')
                if message_type == 'ciphertext' and not body:
                    body = '[Encrypted Message]'
                
                # Get timestamp
                timestamp = message_data.get('timestamp', datetime.now().timestamp())
                
                # If timestamp is not found, try to get from _data
                if not timestamp and '_data' in message_data:
                    timestamp = message_data['_data'].get('t', datetime.now().timestamp())
                
                # Get chat ID
                chat_id = message_data.get('chatId', from_phone)
                
                # Get sender name (from chat name or metadata)
                sender_name = message_data.get('senderName', '')
                if not sender_name and '_data' in message_data:
                    sender_name = message_data['_data'].get('notifyName', '')
                if not sender_name and 'chat' in message_data:
                    sender_name = message_data['chat'].get('name', '')
                
                # Debug logging
                log_activity(f"Processing message: from={from_phone}, body={body}, timestamp={timestamp}, sender_name={sender_name}")
                
                # Filter out invalid messages
                if not from_phone or not body or from_phone == "" or body == "":
                    log_activity(f"Skipping invalid message: from={from_phone}, body={body}")
                    return None
                
                # Filter out system messages and status updates
                if body.lower() in ['incoming', 'outgoing', 'status', 'ready', 'connected', 'disconnected']:
                    log_activity(f"Skipping system message: {body}")
                    return None
                
                # Convert timestamp to ISO format
                try:
                    # WhatsApp timestamp is in seconds, convert to datetime
                    message_datetime = datetime.fromtimestamp(timestamp)
                    iso_timestamp = message_datetime.isoformat()
                except:
                    iso_timestamp = datetime.now().isoformat()
                
                # Determine message direction based on fromMe flag
                is_from_me = message_data.get('fromMe', False)
                direction = 'outgoing' if is_from_me else 'incoming'
                
                # Additional check: if the sender is the active manager, it's outgoing
                active_manager_phone = '66803465784'  # Active profile phone number
                if from_phone == active_manager_phone:
                    direction = 'outgoing'
                elif not is_from_me:
                    direction = 'incoming'
                
                # Create message object in our format
                message = {
                    'id': f"msg_{message_id}_{session_id}",
                    'from_phone': phone_number,
                    'display_phone': sender_name if sender_name else phone_number,
                    'direction': direction,
                    'message': body,
                    'type': 'incoming',
                    'status': 'unread',
                    'timestamp': iso_timestamp,
                    'profile_id': session_id,
                    'ai_processed': False,
                    'auto_replied': False,
                    'sentiment': None,
                    'intent': None,
                    'priority': 'normal',
                    'metadata': {
                        'chat_id': chat_id,
                        'message_id': message_id,
                        'is_group': message_data.get('isGroup', False),
                        'group_name': message_data.get('groupName'),
                        'sender_name': sender_name,
                        'session_id': session_id,
                        'original_data': message_data
                    }
                }
                
                # Check for duplicate messages (same content, same sender, within 5 seconds)
                duplicate_found = False
                current_time = datetime.now().timestamp()
                
                for existing_msg in mock_incoming_messages:
                    if (existing_msg.get('from_phone') == phone_number and 
                        existing_msg.get('message') == body and
                        abs(current_time - datetime.fromisoformat(existing_msg.get('timestamp', '')).timestamp()) < 5):
                        duplicate_found = True
                        log_activity(f"Skipping duplicate message from {phone_number}: {body[:50]}...")
                        break
                
                if not duplicate_found:
                    # Add to our message store
                    mock_incoming_messages.append(message)
                    
                    # Log the activity
                    log_activity(f"New message received from {phone_number} via session {session_id}: {body[:50]}...")
                    
                    return message
                else:
                    return None
            else:
                log_error(f"Invalid message data format: {type(message_data)}")
                return None
            
        except Exception as e:
            log_error(f"Error processing incoming message: {str(e)}")
            return None
    
    def fetch_messages_for_session(self, session_id, limit=50):
        """
        Fetch messages from WhatsApp API for a specific session
        
        Args:
            session_id (str): The session ID
            limit (int): Maximum number of messages to fetch
            
        Returns:
            list: List of processed messages
        """
        try:
            # Call WhatsApp API to get messages
            url = f"{self.whatsapp_api_base_url}/chat/fetchMessages/{session_id}"
            payload = {
                "limit": limit,
                "chatId": "all"
            }
            
            headers = {
                "Content-Type": "application/json",
                "x-api-key": self.api_key
            }
            
            response = requests.post(url, json=payload, headers=headers, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                messages = data.get('messages', [])
                
                processed_messages = []
                for msg in messages:
                    processed_msg = self.process_incoming_message(session_id, msg)
                    if processed_msg:
                        processed_messages.append(processed_msg)
                
                return processed_messages
            else:
                log_error(f"Failed to fetch messages from WhatsApp API: {response.status_code}")
                return []
                
        except requests.RequestException as e:
            log_error(f"Request error fetching messages: {str(e)}")
            return []
        except Exception as e:
            log_error(f"Error fetching messages: {str(e)}")
            return []
    
    def get_messages_by_session(self, session_id=None, limit=50):
        """
        Get messages filtered by session ID
        
        Args:
            session_id (str): Optional session ID to filter by
            limit (int): Maximum number of messages to return
            
        Returns:
            list: Filtered messages
        """
        if session_id:
            # Filter messages by session
            filtered_messages = [msg for msg in mock_incoming_messages 
                              if msg.get('profile_id') == session_id]
        else:
            filtered_messages = mock_incoming_messages
        
        # Sort by timestamp (newest first) and limit
        sorted_messages = sorted(filtered_messages, 
                               key=lambda x: x.get('timestamp', ''), 
                               reverse=True)
        
        # Log for debugging
        log_activity(f"Retrieved {len(sorted_messages[:limit])} messages for session {session_id or 'all'}")
        
        return sorted_messages[:limit]

    def start_message_listener(self, session_id):
        """
        Start listening for real-time messages from WhatsApp API
        
        Args:
            session_id (str): The session ID to listen for
            
        Returns:
            bool: True if listener started successfully
        """
        try:
            # Set up webhook for real-time messages
            webhook_url = f"http://localhost:5001/api/messages/webhook"
            
            # Register webhook with WhatsApp API
            url = f"{self.whatsapp_api_base_url}/webhook/register"
            payload = {
                "sessionId": session_id,
                "webhookUrl": webhook_url,
                "events": ["message", "message_create", "message_revoke_everyone", "message_revoke_me"]
            }
            
            headers = {
                "Content-Type": "application/json",
                "x-api-key": self.api_key
            }
            
            response = requests.post(url, json=payload, headers=headers, timeout=10)
            
            if response.status_code == 200:
                log_activity(f"Webhook registered successfully for session {session_id}")
                return True
            else:
                log_error(f"Failed to register webhook for session {session_id}: {response.status_code}")
                return False
                
        except requests.RequestException as e:
            log_error(f"Request error setting up message listener: {str(e)}")
            return False
        except Exception as e:
            log_error(f"Error setting up message listener: {str(e)}")
            return False
    
    def get_all_messages(self, limit=100):
        """
        Get all messages (both incoming and outgoing)
        
        Args:
            limit (int): Maximum number of messages to return
            
        Returns:
            list: All messages sorted by timestamp
        """
        try:
            # Get all messages from our data store
            all_messages = mock_incoming_messages.copy()
            
            # Add direction information if not present
            for message in all_messages:
                if 'direction' not in message:
                    # Determine direction based on message properties
                    if message.get('from_me', False):
                        message['direction'] = 'outgoing'
                    else:
                        message['direction'] = 'incoming'
            
            # Sort by timestamp (newest first) and limit
            sorted_messages = sorted(all_messages, 
                                   key=lambda x: x.get('timestamp', ''), 
                                   reverse=True)
            
            log_activity(f"Retrieved {len(sorted_messages[:limit])} total messages")
            
            return sorted_messages[:limit]
            
        except Exception as e:
            log_error(f"Error getting all messages: {str(e)}")
            return []

# Global instance
whatsapp_message_service = WhatsAppMessageService() 