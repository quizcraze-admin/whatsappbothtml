"""
AI Service - GPT ve Claude entegrasyonu
"""
import openai
import anthropic
import os
from datetime import datetime
from typing import Dict, List, Optional, Tuple
from models.data_store import log_error, log_activity

class AIService:
    def __init__(self):
        # API anahtarları
        self.openai_client = None
        self.anthropic_client = None
        
        # API anahtarlarını yükle
        self.setup_clients()
        
        # AI ayarları
        self.default_provider = "openai"  # veya "anthropic"
        self.max_tokens = 150
        self.temperature = 0.7
        
        # Eğitim verilerini yükle
        self.training_data = self._load_training_data()
        
    def _load_training_data(self) -> str:
        """AI eğitim verilerini yükle"""
        try:
            training_file = "data/ai_training_data.txt"
            if os.path.exists(training_file):
                with open(training_file, 'r', encoding='utf-8') as f:
                    return f.read()
            else:
                log_error("AI training data file not found")
                return ""
        except Exception as e:
            log_error(f"Error loading training data: {str(e)}")
            return ""
        
    def setup_clients(self):
        """AI istemcilerini kurulum"""
        try:
            # .env dosyasından API key'leri yükle
            from dotenv import load_dotenv
            load_dotenv()
            
            # OpenAI
            openai_key = os.getenv('OPENAI_API_KEY')
            if openai_key and openai_key.strip():
                self.openai_client = openai.OpenAI(api_key=openai_key)
                log_activity("OpenAI client initialized successfully", 'info')
            else:
                log_activity("OpenAI API key not found in .env file", 'warning')
                
            # Anthropic
            anthropic_key = os.getenv('ANTHROPIC_API_KEY')
            if anthropic_key and anthropic_key.strip():
                self.anthropic_client = anthropic.Anthropic(api_key=anthropic_key)
                log_activity("Anthropic client initialized successfully", 'info')
            else:
                log_activity("Anthropic API key not found in .env file", 'warning')
                
        except Exception as e:
            log_error(f"AI clients setup error: {str(e)}")
    
    def generate_response(self, message_text: str, context: Dict = None) -> Tuple[str, bool]:
        """Ana yanıt üretim fonksiyonu"""
        try:
            # .env dosyasından API key'leri tekrar kontrol et
            from dotenv import load_dotenv
            load_dotenv()
            
            openai_key = os.getenv('OPENAI_API_KEY')
            anthropic_key = os.getenv('ANTHROPIC_API_KEY')
            
            # API anahtarları kontrol et
            if (not openai_key or not openai_key.strip()) and (not anthropic_key or not anthropic_key.strip()):
                log_activity("No API keys found in .env file, using mock data", 'info')
                return self._generate_mock_response(message_text, context), True
            
            # Önce OpenAI'yi dene
            if self.openai_client and self.default_provider == "openai":
                return self._generate_openai_response(message_text, context)
            
            # Sonra Anthropic'i dene
            if self.anthropic_client and self.default_provider == "anthropic":
                return self._generate_anthropic_response(message_text, context)
            
            # Fallback
            return self._generate_fallback_response(message_text), True
            
        except Exception as e:
            log_error(f"AI response generation error: {str(e)}")
            return self._generate_fallback_response(message_text), True
    
    def _generate_openai_response(self, message_text: str, context: Dict = None) -> Tuple[str, bool]:
        """OpenAI GPT ile yanıt üret"""
        try:
            # Sistem prompt'u oluştur
            system_prompt = self._build_system_prompt(context)
            
            response = self.openai_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": message_text}
                ],
                max_tokens=self.max_tokens,
                temperature=self.temperature
            )
            
            ai_response = response.choices[0].message.content.strip()
            log_activity(f"OpenAI response generated for message: {message_text[:50]}...", 'info')
            
            return ai_response, True
            
        except Exception as e:
            log_error(f"OpenAI response error: {str(e)}")
            return self._generate_fallback_response(message_text), False
    
    def _generate_anthropic_response(self, message_text: str, context: Dict = None) -> Tuple[str, bool]:
        """Anthropic Claude ile yanıt üret"""
        try:
            # Sistem prompt'u oluştur
            system_prompt = self._build_system_prompt(context)
            
            response = self.anthropic_client.messages.create(
                model="claude-3-sonnet-20240229",
                max_tokens=self.max_tokens,
                temperature=self.temperature,
                system=system_prompt,
                messages=[
                    {"role": "user", "content": message_text}
                ]
            )
            
            ai_response = response.content[0].text.strip()
            log_activity(f"Claude response generated for message: {message_text[:50]}...", 'info')
            
            return ai_response, True
            
        except Exception as e:
            log_error(f"Claude response error: {str(e)}")
            return self._generate_fallback_response(message_text), False
    
    def _build_system_prompt(self, context: Dict = None) -> str:
        """Sistem prompt'u oluştur"""
        # Eğitim verilerini temel prompt olarak kullan
        base_prompt = self.training_data if self.training_data else """Sen bir WhatsApp müşteri hizmetleri asistanısın. 
        Türkçe olarak kısa, net ve yardımcı yanıtlar ver.
        Maksimum 2-3 cümle kullan.
        Profesyonel ama samimi bir ton kullan."""
        
        if context:
            # Profil bilgisi
            if context.get('profile_name'):
                base_prompt += f"\nBu {context['profile_name']} adlı profil için yanıt veriyorsun."
            
            # Mesaj geçmişi
            if context.get('message_history'):
                base_prompt += f"\nÖnceki mesaj geçmişi: {context['message_history'][-3:]}"
            
            # Özel talimatlar
            if context.get('custom_instructions'):
                base_prompt += f"\nÖzel talimatlar: {context['custom_instructions']}"
        
        return base_prompt
    
    def _generate_mock_response(self, message_text: str, context: Dict = None) -> str:
        """Mock AI yanıtları (API anahtarları yoksa)"""
        import random
        
        # Mesaj içeriğine göre akıllı yanıtlar
        message_lower = message_text.lower()
        
        # Kampanya ile ilgili sorular
        if any(word in message_lower for word in ['kampanya', 'campaign', 'bonus', 'promosyon']):
            responses = [
                "Great! We have special campaigns for new members. You can get up to 130% bonus on your first deposit!",
                "Welcome! We offer exclusive campaigns with up to 130% first deposit bonus and weekly cashback.",
                "Perfect timing! We have amazing campaigns with 130% bonus and special VIP privileges."
            ]
            return random.choice(responses)
        
        # Promosyon kodu soruları
        elif any(word in message_lower for word in ['kod', 'code', 'promo']):
            return "Use promo code GELKAZAN50 during registration to get your special bonus!"
        
        # Kayıt soruları
        elif any(word in message_lower for word in ['kayıt', 'register', 'sign up', 'join']):
            return "You can register easily through our website. Don't forget to use promo code GELKAZAN50!"
        
        # VIP ayrıcalıkları
        elif any(word in message_lower for word in ['vip', 'privilege', 'special']):
            return "VIP members get monthly $100 bonus and up to 10% weekly cashback. Contact us for VIP access!"
        
        # Destek soruları
        elif any(word in message_lower for word in ['destek', 'support', 'help', 'yardım']):
            return "We provide 24/7 support! Our team is always here to help you with any questions."
        
        # Selamlaşma
        elif any(word in message_lower for word in ['merhaba', 'hello', 'hi', 'selam']):
            responses = [
                "Hello! How can I help you today?",
                "Hi there! Welcome to our service. How may I assist you?",
                "Hello! I'm here to help you with any questions about our services."
            ]
            return random.choice(responses)
        
        # Teşekkür
        elif any(word in message_lower for word in ['teşekkür', 'thanks', 'thank you']):
            return "You're welcome! Feel free to ask if you need anything else."
        
        # Fiyat/ücret soruları
        elif any(word in message_lower for word in ['fiyat', 'price', 'cost', 'ücret']):
            return "We offer competitive rates and special bonuses. Contact us for detailed pricing information."
        
        # Genel yanıtlar
        else:
            responses = [
                "Thank you for your message! How can I assist you today?",
                "I understand your inquiry. Let me help you with that.",
                "Thanks for reaching out! I'll be happy to help you.",
                "Hello! I'm here to provide you with the best service possible."
            ]
            return random.choice(responses)
    
    def _generate_fallback_response(self, message_text: str) -> str:
        """Acil durum yanıtları"""
        fallback_responses = [
            "Mesajınızı aldık, en kısa sürede size dönüş yapacağız. 🙏",
            "Merhaba! Mesajınız için teşekkürler, yakında yanıtlayacağız.",
            "Size yardımcı olmak için buradayız! Biraz bekleyebilir misiniz?",
            "Mesajınızı inceliyoruz, kısa süre içinde geri dönüş yapacağız.",
            "Merhaba! Sorunuzla ilgileneceğiz, lütfen biraz sabırlı olun."
        ]
        
        # Basit anahtar kelime analizi
        message_lower = message_text.lower()
        
        if any(word in message_lower for word in ['merhaba', 'selam', 'hello', 'hi']):
            return "Merhaba! Size nasıl yardımcı olabilirim?"
        elif any(word in message_lower for word in ['teşekkür', 'sağol', 'thanks']):
            return "Rica ederiz! Başka bir konuda yardıma ihtiyacınız varsa çekinmeyin."
        elif any(word in message_lower for word in ['fiyat', 'ücret', 'price']):
            return "Fiyat bilgileri için lütfen bekleyin, size detaylı bilgi göndereceğiz."
        else:
            import random
            return random.choice(fallback_responses)

# Global AI service instance
ai_service = AIService() 