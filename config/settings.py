"""
Application configuration and settings
"""
from datetime import datetime, timedelta
import random
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Flask configuration
class Config:
    SECRET_KEY = 'your-secret-key-here'
    DEBUG = True
    HOST = '0.0.0.0'
    PORT = 5001
    
    # WhatsApp API configuration
    WHATSAPP_API_URL = 'http://localhost:3000'
    WHATSAPP_API_TIMEOUT = 5
    WHATSAPP_API_KEY = os.getenv('API_KEY', 'test-api-key-123')
    
    # Real-time update intervals (seconds)
    SYSTEM_INFO_INTERVAL = 30
    SYSTEM_METRICS_INTERVAL = 15
    DASHBOARD_STATS_INTERVAL = 30
    PERFORMANCE_DATA_INTERVAL = 15
    HEALTH_DATA_INTERVAL = 20
    ACTIVITY_FEED_INTERVAL = 30

# Default application settings
default_settings = {
    'manager': 'John Doe',
    'min_wait': 8,
    'max_wait': 12,
    'break_after': 40,
    'break_random': 10,
    'break_min': 3,
    'break_max': 5,
    'max_hourly': 100,
    'max_daily': 500,
    'ai_enabled': True,
    'auto_reply': False,
    'webhook_enabled': True,
    'notification_enabled': True,
    'log_level': 'info'
}

# Current settings (will be modified at runtime)
current_settings = default_settings.copy()

# Proxy pool configuration
proxy_pool = [
    {
        'id': 'proxy1',
        'ip': '192.168.1.100',
        'port': 8080,
        'type': 'residential',
        'location': 'Turkey',
        'status': 'active',
        'last_used': None,
        'usage_count': 0
    },
    {
        'id': 'proxy2', 
        'ip': '192.168.1.101',
        'port': 8081,
        'type': 'datacenter',
        'location': 'Germany',
        'status': 'active',
        'last_used': None,
        'usage_count': 0
    },
    {
        'id': 'proxy3',
        'ip': '192.168.1.102', 
        'port': 8082,
        'type': 'residential',
        'location': 'France',
        'status': 'inactive',
        'last_used': None,
        'usage_count': 0
    }
] 