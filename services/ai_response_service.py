"""
AI Response Service - Otomatik yanıt yönetimi
"""
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from services.ai_service import ai_service
from services.whatsapp_message_service import whatsapp_message_service
from models.data_store import log_error, log_activity
import threading
import time

class AIResponseService:
    def __init__(self):
        self.enabled = False
        self.response_delay = 5  # saniye
        self.max_responses_per_chat = 10  # sohbet başına günlük limit
        self.response_history = {}  # chat_id -> responses today
        self.processing_queue = []
        self.is_processing = False
        
    def enable_auto_response(self, profile_id: str = None):
        """Otomatik yanıtları etkinleştir"""
        self.enabled = True
        log_activity(f"AI auto-response enabled for profile: {profile_id or 'all'}", 'info')
    
    def disable_auto_response(self):
        """Otomatik yanıtları devre dışı bırak"""
        self.enabled = False
        log_activity("AI auto-response disabled", 'info')
    
    def should_respond_to_message(self, message: Dict) -> bool:
        """Mesaja yanıt verilmeli mi kontrol et"""
        if not self.enabled:
            return False
            
        # Sadece gelen mesajlara yanıt ver
        if message.get('direction') != 'incoming':
            return False
            
        # Bot mesajlarına yanıt verme
        if message.get('from_bot', False):
            return False
            
        # Günlük limit kontrolü
        chat_id = message.get('chat_id', '')
        today = datetime.now().date()
        
        if chat_id not in self.response_history:
            self.response_history[chat_id] = {'date': today, 'count': 0}
        
        chat_history = self.response_history[chat_id]
        
        # Tarihi güncelle
        if chat_history['date'] != today:
            chat_history['date'] = today
            chat_history['count'] = 0
        
        # Limit kontrolü
        if chat_history['count'] >= self.max_responses_per_chat:
            return False
            
        return True
    
    def process_incoming_message(self, session_id: str, message: Dict):
        """Gelen mesajı işle ve AI yanıtı oluştur"""
        if not self.should_respond_to_message(message):
            return
        
        # İşleme kuyruğuna ekle
        self.processing_queue.append({
            'session_id': session_id,
            'message': message,
            'timestamp': datetime.now()
        })
        
        # İşleme thread'ini başlat
        if not self.is_processing:
            threading.Thread(target=self._process_queue, daemon=True).start()
    
    def _process_queue(self):
        """İşleme kuyruğunu çalıştır"""
        self.is_processing = True
        
        while self.processing_queue:
            try:
                item = self.processing_queue.pop(0)
                self._generate_and_send_response(item)
                
                # Yanıtlar arasında gecikme
                time.sleep(self.response_delay)
                
            except Exception as e:
                log_error(f"Queue processing error: {str(e)}")
        
        self.is_processing = False
    
    def _generate_and_send_response(self, item: Dict):
        """AI yanıtı oluştur ve gönder"""
        try:
            session_id = item['session_id']
            message = item['message']
            
            # Context bilgisi oluştur
            context = self._build_message_context(session_id, message)
            
            # AI yanıtı üret
            ai_response, success = ai_service.generate_response(
                message['content'], 
                context
            )
            
            if ai_response:
                # WhatsApp'a gönder
                self._send_response(session_id, message['chat_id'], ai_response)
                
                # Yanıt sayacını artır
                chat_id = message.get('chat_id', '')
                if chat_id in self.response_history:
                    self.response_history[chat_id]['count'] += 1
                
                log_activity(f"AI response sent to {message['from_phone']}: {ai_response[:50]}...", 'success')
            
        except Exception as e:
            log_error(f"Response generation error: {str(e)}")
    
    def _build_message_context(self, session_id: str, current_message: Dict) -> Dict:
        """Mesaj context'i oluştur"""
        context = {
            'session_id': session_id,
            'from_phone': current_message.get('from_phone'),
            'chat_id': current_message.get('chat_id'),
            'timestamp': current_message.get('timestamp')
        }
        
        # Son mesajları al (geçmiş için)
        try:
            recent_messages = whatsapp_message_service.get_messages_by_session(session_id, 5)
            context['message_history'] = [msg['content'] for msg in recent_messages]
        except:
            context['message_history'] = []
        
        # Profil bilgisini al
        try:
            from models.data_store import mock_profiles
            profile = next((p for p in mock_profiles if p['id'] == session_id), None)
            if profile:
                context['profile_name'] = profile['name']
        except:
            pass
        
        return context
    
    def _send_response(self, session_id: str, chat_id: str, response_text: str):
        """WhatsApp API'ye yanıt gönder"""
        try:
            import requests
            import os
            
            # WhatsApp API ayarları
            WHATSAPP_API_BASE_URL = "http://localhost:3000"
            API_KEY = os.getenv('API_KEY', 'test-api-key-123')
            
            payload = {
                "chatId": chat_id,
                "contentType": "string",
                "content": response_text,
                "options": {}
            }
            
            headers = {
                "Content-Type": "application/json",
                "x-api-key": API_KEY
            }
            
            url = f"{WHATSAPP_API_BASE_URL}/client/sendMessage/{session_id}"
            
            response = requests.post(url, json=payload, headers=headers, timeout=30)
            
            if response.status_code == 200:
                # Gönderilen mesajı kaydet
                self._save_outgoing_message(session_id, chat_id, response_text)
            else:
                log_error(f"Failed to send AI response: {response.status_code}")
                
        except Exception as e:
            log_error(f"Send response error: {str(e)}")
    
    def _save_outgoing_message(self, session_id: str, chat_id: str, content: str):
        """Gönderilen mesajı kaydet"""
        try:
            outgoing_message = {
                'id': f"ai_msg_{int(datetime.now().timestamp())}",
                'session_id': session_id,
                'chat_id': chat_id,
                'content': content,
                'direction': 'outgoing',
                'from_bot': True,
                'from_phone': 'AI Bot',
                'to_phone': chat_id,
                'timestamp': datetime.now().isoformat(),
                'status': 'sent',
                'message_type': 'text'
            }
            
            # Mesajlar listesine ekle
            from models.data_store import mock_incoming_messages
            mock_incoming_messages.append(outgoing_message)
            
        except Exception as e:
            log_error(f"Save outgoing message error: {str(e)}")

# Global AI response service instance
ai_response_service = AIResponseService() 