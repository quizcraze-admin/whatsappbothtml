"""
Messages API Routes
Handles message-related endpoints
"""
from flask import Blueprint, request, jsonify
from datetime import datetime
import requests
import os
from dotenv import load_dotenv

from models.data_store import mock_incoming_messages, log_error
from services.whatsapp_message_service import whatsapp_message_service

# Load environment variables from .env file
load_dotenv()

# Create blueprint
messages_bp = Blueprint('messages', __name__, url_prefix='/api/messages')

# WhatsApp API Configuration
WHATSAPP_API_BASE_URL = "http://localhost:3000"
API_KEY = os.getenv('API_KEY', 'test-api-key-123')

@messages_bp.route('/send', methods=['POST'])
def send_message():
    """Send message via WhatsApp API through Flask proxy"""
    try:
        data = request.get_json()
        
        if not data.get('sessionId'):
            return jsonify({'error': 'Session ID is required'}), 400
        
        if not data.get('chatId'):
            return jsonify({'error': 'Chat ID is required'}), 400
        
        if not data.get('content'):
            return jsonify({'error': 'Message content is required'}), 400
        
        session_id = data['sessionId']
        chat_id = data['chatId']
        content = data['content']
        
        # Prepare request to WhatsApp API
        payload = {
            "chatId": chat_id,
            "contentType": "string",
            "content": content,
            "options": {}
        }
        
        headers = {
            "Content-Type": "application/json",
            "x-api-key": API_KEY
        }
        
        # Send request to WhatsApp API
        url = f"{WHATSAPP_API_BASE_URL}/client/sendMessage/{session_id}"
        
        log_error(f"Attempting to send WhatsApp message via proxy: {url}")
        log_error(f"Request payload: {payload}")
        
        response = requests.post(url, json=payload, headers=headers, timeout=30)
        
        log_error(f"WhatsApp API response status: {response.status_code}")
        log_error(f"WhatsApp API response text: {response.text}")
        
        if response.status_code == 200:
            result = response.json()
            log_error(f"WhatsApp API response: {result}")
            
            if result.get('success'):
                log_error(f"Message sent successfully via WhatsApp API")
                return jsonify({'success': True, 'message': 'Message sent successfully'})
            else:
                return jsonify({'error': result.get('error', 'Failed to send message')}), 500
        else:
            return jsonify({'error': f'WhatsApp API returned status {response.status_code}'}), 500
            
    except requests.exceptions.ConnectionError:
        log_error("Connection error: WhatsApp API not available")
        return jsonify({'error': 'WhatsApp API not available'}), 503
    except Exception as e:
        log_error(f"Error sending message via proxy: {str(e)}")
        return jsonify({'error': 'Failed to send message'}), 500

@messages_bp.route('/incoming', methods=['GET'])
def get_incoming_messages():
    """Get all incoming messages from WhatsApp API"""
    try:
        # Get query parameters for filtering
        session_id = request.args.get('session_id')
        limit = int(request.args.get('limit', 50))
        
        # Get messages from our data store (filtered by session if provided)
        messages = whatsapp_message_service.get_messages_by_session(session_id, limit)
        
        # If no messages found and session_id is provided, try to fetch from WhatsApp API
        if not messages and session_id:
            try:
                real_time_messages = whatsapp_message_service.fetch_messages_for_session(session_id, limit)
                if real_time_messages:
                    return jsonify(real_time_messages)
            except Exception as e:
                log_error(f"Failed to fetch from WhatsApp API: {str(e)}")
        
        return jsonify(messages)
        
    except Exception as e:
        log_error(f"Error fetching incoming messages: {str(e)}")
        return jsonify({'error': 'Failed to fetch messages'}), 500

@messages_bp.route('/', methods=['GET'])
def get_messages():
    """Get all messages (both incoming and outgoing)"""
    try:
        # Get query parameters for filtering
        message_type = request.args.get('type', 'all')
        limit = int(request.args.get('limit', 50))
        
        # Use the service to get all messages
        all_messages = whatsapp_message_service.get_all_messages(limit)
        
        # Filter messages based on type
        if message_type == 'incoming':
            filtered_messages = [m for m in all_messages if m.get('direction') == 'incoming']
        elif message_type == 'outgoing':
            filtered_messages = [m for m in all_messages if m.get('direction') == 'outgoing']
        else:
            filtered_messages = all_messages
        
        # Sort by timestamp (newest first) and limit
        sorted_messages = sorted(filtered_messages, key=lambda x: x.get('timestamp', ''), reverse=True)
        limited_messages = sorted_messages[:limit]
        
        return jsonify(limited_messages)
    except Exception as e:
        log_error(f"Error fetching messages: {str(e)}")
        return jsonify({'error': 'Failed to fetch messages'}), 500

@messages_bp.route('/<message_id>/mark-read', methods=['POST'])
def mark_message_as_read(message_id):
    """Mark a message as read"""
    try:
        # Find the message in mock data
        for message in mock_incoming_messages:
            if message.get('id') == message_id:
                # Don't mark outgoing messages as read
                if message.get('direction') == 'outgoing':
                    return jsonify({'error': 'Cannot mark outgoing messages as read'}), 400
                
                message['status'] = 'read'
                return jsonify({'success': True, 'message_id': message_id})
        
        return jsonify({'error': 'Message not found'}), 404
        
    except Exception as e:
        log_error(f"Error marking message as read: {str(e)}")
        return jsonify({'error': 'Failed to mark message as read'}), 500

@messages_bp.route('/mark-all-read', methods=['POST'])
def mark_all_messages_as_read():
    """Mark all unread incoming messages as read"""
    try:
        # Mark all unread incoming messages as read
        updated_count = 0
        for message in mock_incoming_messages:
            if message.get('status') == 'unread' and message.get('direction') != 'outgoing':
                message['status'] = 'read'
                updated_count += 1
        
        return jsonify({
            'success': True, 
            'updated_count': updated_count,
            'message': f'Marked {updated_count} incoming messages as read'
        })
        
    except Exception as e:
        log_error(f"Error marking all messages as read: {str(e)}")
        return jsonify({'error': 'Failed to mark all messages as read'}), 500

@messages_bp.route('/<message_id>', methods=['DELETE'])
def delete_message(message_id):
    """Delete a message"""
    try:
        # Find and remove the message from mock data
        for i, message in enumerate(mock_incoming_messages):
            if message.get('id') == message_id:
                deleted_message = mock_incoming_messages.pop(i)
                return jsonify({'success': True, 'message_id': message_id})
        
        return jsonify({'error': 'Message not found'}), 404
        
    except Exception as e:
        log_error(f"Error deleting message: {str(e)}")
        return jsonify({'error': 'Failed to delete message'}), 500

@messages_bp.route('/webhook', methods=['POST'])
def webhook_message():
    """Webhook endpoint for receiving real-time messages from WhatsApp API"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No data received'}), 400
        
        # Extract session ID and message data
        session_id = data.get('session_id')
        message_data = data.get('message')
        
        if not session_id or not message_data:
            return jsonify({'error': 'Missing session_id or message data'}), 400
        
        # Process the message (both incoming and outgoing)
        processed_message = whatsapp_message_service.process_incoming_message(session_id, message_data)
        
        if processed_message:
            return jsonify({
                'success': True,
                'message_id': processed_message['id'],
                'message': 'Message processed successfully'
            })
        else:
            return jsonify({'error': 'Failed to process message'}), 500
            
    except Exception as e:
        log_error(f"Error processing webhook message: {str(e)}")
        return jsonify({'error': 'Failed to process webhook'}), 500

@messages_bp.route('/cleanup', methods=['POST'])
def cleanup_messages():
    """Clean up invalid and duplicate messages"""
    try:
        from models.data_store import clear_invalid_messages
        clear_invalid_messages()
        
        return jsonify({
            'success': True,
            'message': 'Messages cleaned up successfully',
            'remaining_count': len(mock_incoming_messages)
        })
    except Exception as e:
        log_error(f"Error cleaning up messages: {str(e)}")
        return jsonify({'error': 'Failed to cleanup messages'}), 500

@messages_bp.route('/start-listener', methods=['POST'])
def start_message_listener():
    """Start listening for real-time messages from WhatsApp API"""
    try:
        data = request.get_json()
        session_id = data.get('session_id')
        
        if not session_id:
            return jsonify({'error': 'Session ID is required'}), 400
        
        # Start the message listener
        success = whatsapp_message_service.start_message_listener(session_id)
        
        if success:
            return jsonify({
                'success': True,
                'message': f'Message listener started for session {session_id}'
            })
        else:
            return jsonify({'error': 'Failed to start message listener'}), 500
            
    except Exception as e:
        log_error(f"Error starting message listener: {str(e)}")
        return jsonify({'error': 'Failed to start message listener'}), 500

 