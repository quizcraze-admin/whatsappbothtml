"""
Webhook API Routes
Handles WhatsApp webhook endpoints
"""
from flask import Blueprint, request, jsonify
from datetime import datetime
import random
import json

from models.data_store import mock_incoming_messages, log_activity, log_error
from services.whatsapp_message_service import whatsapp_message_service
from services.ai_response_service import ai_response_service

# Create blueprint
webhook_bp = Blueprint('webhook', __name__, url_prefix='/api/webhook')

@webhook_bp.route('/incoming', methods=['POST'])
def whatsapp_incoming_message():
    """Handle incoming messages from WhatsApp API"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No data received'}), 400
        
        # Try to extract session ID from different possible fields
        session_id = data.get('sessionId') or data.get('session_id') or data.get('session')
        
        # Try to extract message data from different possible fields
        message_data = data.get('messageData', {}) or data.get('message', {}) or data.get('lastMessage', {})
        
        # If we have chat data, try to get message from there
        if not message_data and 'chat' in data:
            chat_data = data.get('chat', {})
            message_data = chat_data.get('lastMessage', {})
        
        if not session_id:
            return jsonify({'error': 'Missing sessionId'}), 400
        
        if not message_data:
            return jsonify({'error': 'Missing messageData'}), 400
        
        # Use the WhatsApp message service to process the message
        processed_message = whatsapp_message_service.process_incoming_message(session_id, message_data)
        
        if processed_message:
            # *** YENİ: AI otomatik yanıt işleme ***
            ai_response_service.process_incoming_message(session_id, processed_message)
            
            return jsonify({
                'status': 'success',
                'message_id': processed_message['id'],
                'session_id': session_id,
                'processed': True,
                'ai_processing': True  # AI işleme başladığını belirt
            })
        else:
            return jsonify({'error': 'Failed to process message'}), 500
        
    except Exception as e:
        log_error(f"WhatsApp incoming message processing error: {str(e)}")
        return jsonify({'error': 'Failed to process incoming message'}), 500

@webhook_bp.route('/message', methods=['POST'])
def whatsapp_message_event():
    """Handle WhatsApp message events (including ciphertext)"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No data received'}), 400
        
        # Extract session ID
        session_id = data.get('sessionId') or data.get('session_id') or data.get('session')
        
        if not session_id:
            return jsonify({'error': 'Missing sessionId'}), 400
        
        # Extract message data
        message_data = data.get('message', {})
        
        if not message_data:
            return jsonify({'error': 'Missing message data'}), 400
        
        # Use the WhatsApp message service to process the message
        processed_message = whatsapp_message_service.process_incoming_message(session_id, message_data)
        
        if processed_message:
            # *** YENİ: AI otomatik yanıt işleme ***
            ai_response_service.process_incoming_message(session_id, processed_message)
            
            log_activity(f"Message event processed from {processed_message['from_phone']} via session {session_id}", 'info')
            
            return jsonify({
                'status': 'success',
                'message_id': processed_message['id'],
                'processed': True,
                'ai_processing': True  # AI işleme başladığını belirt
            })
        else:
            log_error(f"Failed to process message event for session {session_id}")
            return jsonify({'error': 'Failed to process message'}), 500
        
    except Exception as e:
        log_error(f"Message event processing error: {str(e)}")
        return jsonify({'error': 'Failed to process message event'}), 500

@webhook_bp.route('/message_create', methods=['POST'])
def whatsapp_message_create_event():
    """Handle WhatsApp message_create events"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No data received'}), 400
        
        # Extract session ID
        session_id = data.get('sessionId') or data.get('session_id') or data.get('session')
        
        if not session_id:
            return jsonify({'error': 'Missing sessionId'}), 400
        
        # Extract message data from WhatsApp API format
        # WhatsApp API sends: { dataType, data, sessionId }
        # data contains the message object
        message_data = data.get('data', {})
        
        # If data is not found, try to get from message field
        if not message_data:
            message_data = data.get('message', {})
        
        if not message_data:
            return jsonify({'error': 'Missing message data'}), 400
        
        # Use the WhatsApp message service to process the message
        processed_message = whatsapp_message_service.process_incoming_message(session_id, message_data)
        
        if processed_message:
            # *** YENİ: AI otomatik yanıt işleme ***
            ai_response_service.process_incoming_message(session_id, processed_message)
            
            log_activity(f"Message create event processed from {processed_message['from_phone']} via session {session_id}", 'info')
            
            return jsonify({
                'status': 'success',
                'message_id': processed_message['id'],
                'processed': True,
                'ai_processing': True  # AI işleme başladığını belirt
            })
        else:
            log_error(f"Failed to process message create event for session {session_id}")
            return jsonify({'error': 'Failed to process message'}), 500
        
    except Exception as e:
        log_error(f"Message create event processing error: {str(e)}")
        return jsonify({'error': 'Failed to process message create event'}), 500

@webhook_bp.route('/', methods=['POST'])
@webhook_bp.route('/<session_id>', methods=['POST'])
def whatsapp_webhook(session_id=None):
    """Handle WhatsApp webhook events"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No data received'}), 400
        
        # Extract session ID from URL or data
        if not session_id:
            session_id = data.get('session_id') or data.get('sessionId') or data.get('session')
        
        if not session_id:
            return jsonify({'error': 'Missing session_id'}), 400
        
        # Extract data type and message data from WhatsApp API format
        # WhatsApp API sends: { dataType, data, sessionId }
        data_type = data.get('dataType', '')
        message_data = data.get('data', {})
        
        # Handle different message formats
        if not message_data and data_type == 'message_create':
            # Try to get message from the root level
            message_data = data.get('message', {})
        
        # For message_create events, the message is nested in data.message
        if data_type == 'message_create' and message_data and 'message' in message_data:
            message_data = message_data['message']
        
        # Only process message events
        if data_type not in ['message', 'message_create']:
            return jsonify({'status': 'received', 'message': f'Event type {data_type} ignored'})
        
        if not message_data:
            return jsonify({'status': 'received', 'message': 'No message data'})
        
        # Use the WhatsApp message service to process the message
        processed_message = whatsapp_message_service.process_incoming_message(session_id, message_data)
        
        if processed_message:
            # *** YENİ: AI otomatik yanıt işleme ***
            ai_response_service.process_incoming_message(session_id, processed_message)
            
            log_activity(f"Webhook {data_type} event processed from {processed_message['from_phone']} via session {session_id}", 'info')
            
            return jsonify({
                'status': 'success',
                'message_id': processed_message['id'],
                'processed': True,
                'ai_processing': True  # AI işleme başladığını belirt
            })
        else:
            log_error(f"Failed to process webhook message for session {session_id}")
            return jsonify({'error': 'Failed to process message'}), 500
        
    except Exception as e:
        log_error(f"Webhook processing error: {str(e)}")
        return jsonify({'error': 'Failed to process webhook'}), 500 