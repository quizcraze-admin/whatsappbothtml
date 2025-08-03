#!/usr/bin/env python3
"""
AI Service Test
"""
import os
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from services.ai_service import ai_service

def test_ai_service():
    """AI servisini test et"""
    print("🤖 AI Service Test Başlatılıyor...")
    
    # Test mesajları
    test_messages = [
        "Merhaba, nasılsınız?",
        "Kampanya hakkında bilgi alabilir miyim?",
        "Promosyon kodunuz nedir?",
        "Kayıt linkini paylaşır mısınız?",
        "VIP ayrıcalıkları nelerdir?"
    ]
    
    for i, message in enumerate(test_messages, 1):
        print(f"\n📝 Test {i}: {message}")
        
        try:
            response, success = ai_service.generate_response(message)
            status = "✅" if success else "⚠️"
            print(f"{status} Yanıt: {response}")
        except Exception as e:
            print(f"❌ Hata: {str(e)}")
    
    print("\n🎯 Test tamamlandı!")

if __name__ == "__main__":
    test_ai_service() 