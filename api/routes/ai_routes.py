"""
AI API Routes
AI otomatik yanıt sistemi için endpoint'ler
"""
from flask import Blueprint, request, jsonify
from services.ai_response_service import ai_response_service
from services.ai_service import ai_service
from models.data_store import log_error, log_activity
from datetime import datetime

# Create blueprint
ai_bp = Blueprint('ai', __name__, url_prefix='/api/ai')

@ai_bp.route('/status', methods=['GET'])
def get_ai_status():
    """AI sistemi durumunu al"""
    try:
        return jsonify({
            'enabled': ai_response_service.enabled,
            'response_delay': ai_response_service.response_delay,
            'max_responses_per_chat': ai_response_service.max_responses_per_chat,
            'processing_queue_size': len(ai_response_service.processing_queue),
            'is_processing': ai_response_service.is_processing,
            'openai_available': ai_service.openai_client is not None,
            'anthropic_available': ai_service.anthropic_client is not None,
            'default_provider': ai_service.default_provider
        })
    except Exception as e:
        log_error(f"Error getting AI status: {str(e)}")
        return jsonify({'error': 'Failed to get AI status'}), 500

@ai_bp.route('/enable', methods=['POST'])
def enable_ai_responses():
    """AI otomatik yanıtları etkinleştir"""
    try:
        data = request.get_json() or {}
        profile_id = data.get('profile_id')
        
        ai_response_service.enable_auto_response(profile_id)
        
        return jsonify({
            'success': True,
            'message': 'AI auto-responses enabled',
            'enabled': True
        })
    except Exception as e:
        log_error(f"Error enabling AI responses: {str(e)}")
        return jsonify({'error': 'Failed to enable AI responses'}), 500

@ai_bp.route('/disable', methods=['POST'])
def disable_ai_responses():
    """AI otomatik yanıtları devre dışı bırak"""
    try:
        ai_response_service.disable_auto_response()
        
        return jsonify({
            'success': True,
            'message': 'AI auto-responses disabled',
            'enabled': False
        })
    except Exception as e:
        log_error(f"Error disabling AI responses: {str(e)}")
        return jsonify({'error': 'Failed to disable AI responses'}), 500

@ai_bp.route('/settings', methods=['GET'])
def get_ai_settings():
    """AI ayarlarını al"""
    try:
        return jsonify({
            'response_delay': ai_response_service.response_delay,
            'max_responses_per_chat': ai_response_service.max_responses_per_chat,
            'max_tokens': ai_service.max_tokens,
            'temperature': ai_service.temperature,
            'default_provider': ai_service.default_provider
        })
    except Exception as e:
        log_error(f"Error getting AI settings: {str(e)}")
        return jsonify({'error': 'Failed to get AI settings'}), 500

@ai_bp.route('/settings', methods=['POST'])
def update_ai_settings():
    """AI ayarlarını güncelle"""
    try:
        data = request.get_json()
        
        if 'response_delay' in data:
            ai_response_service.response_delay = max(1, int(data['response_delay']))
        
        if 'max_responses_per_chat' in data:
            ai_response_service.max_responses_per_chat = max(1, int(data['max_responses_per_chat']))
        
        if 'max_tokens' in data:
            ai_service.max_tokens = max(50, min(500, int(data['max_tokens'])))
        
        if 'temperature' in data:
            ai_service.temperature = max(0.0, min(1.0, float(data['temperature'])))
        
        if 'default_provider' in data and data['default_provider'] in ['openai', 'anthropic']:
            ai_service.default_provider = data['default_provider']
        
        log_activity("AI settings updated", 'info')
        
        return jsonify({
            'success': True,
            'message': 'AI settings updated successfully'
        })
    except Exception as e:
        log_error(f"Error updating AI settings: {str(e)}")
        return jsonify({'error': 'Failed to update AI settings'}), 500

@ai_bp.route('/test', methods=['POST'])
def test_ai_response():
    """AI yanıt testi"""
    try:
        data = request.get_json()
        
        if not data.get('message'):
            return jsonify({'error': 'Message is required'}), 400
        
        message_text = data['message']
        context = data.get('context', {})
        
        # AI yanıtı üret
        ai_response, success = ai_service.generate_response(message_text, context)
        
        return jsonify({
            'success': success,
            'message': message_text,
            'ai_response': ai_response,
            'provider_used': ai_service.default_provider
        })
    except Exception as e:
        log_error(f"Error testing AI response: {str(e)}")
        return jsonify({'error': 'Failed to test AI response'}), 500

@ai_bp.route('/statistics', methods=['GET'])
def get_ai_statistics():
    """AI istatistikleri"""
    try:
        # Günlük yanıt sayıları
        today_responses = sum(
            chat_data['count'] 
            for chat_data in ai_response_service.response_history.values()
            if chat_data['date'] == datetime.now().date()
        )
        
        return jsonify({
            'today_responses': today_responses,
            'total_chats': len(ai_response_service.response_history),
            'queue_size': len(ai_response_service.processing_queue),
            'is_enabled': ai_response_service.enabled,
            'response_history': ai_response_service.response_history
        })
    except Exception as e:
        log_error(f"Error getting AI statistics: {str(e)}")
        return jsonify({'error': 'Failed to get AI statistics'}), 500 