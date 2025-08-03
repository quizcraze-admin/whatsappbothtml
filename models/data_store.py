"""
Data store for mock data and global variables
"""
from datetime import datetime, timedelta

# Mock data stores
mock_profiles = []  # No mock profiles - real profiles only
mock_incoming_messages = [
    {
        'id': 'msg_1_asd',
        'from_phone': '905382234789',
        'display_phone': 'Bugra',
        'direction': 'incoming',
        'message': 'Merhaba! Nasılsınız?',
        'type': 'text',
        'status': 'unread',
        'profile_id': 'asd',
        'timestamp': datetime.now().isoformat(),
        'ai_processed': False,
        'sentiment': None,
        'intent': None,
        'priority': 'normal'
    },
    {
        'id': 'msg_2_asd',
        'from_phone': '905382234789',
        'display_phone': 'Burak',
        'direction': 'outgoing',
        'message': 'Merhaba! Size nasıl yardımcı olabilirim?',
        'type': 'text',
        'status': 'delivered',
        'profile_id': 'asd',
        'timestamp': (datetime.now() - timedelta(minutes=5)).isoformat(),
        'ai_processed': True,
        'sentiment': 'positive',
        'intent': 'greeting',
        'priority': 'normal'
    },
    {
        'id': 'msg_3_asd',
        'from_phone': '66803465784',
        'display_phone': 'Test User',
        'direction': 'incoming',
        'message': 'Ürünleriniz hakkında bilgi almak istiyorum',
        'type': 'text',
        'status': 'read',
        'profile_id': 'asd',
        'timestamp': (datetime.now() - timedelta(minutes=15)).isoformat(),
        'ai_processed': True,
        'sentiment': 'positive',
        'intent': 'inquiry',
        'priority': 'high'
    },
    {
        'id': 'msg_4_asd',
        'from_phone': '66803465784',
        'display_phone': 'Test User',
        'direction': 'outgoing',
        'message': 'Tabii! Size katalog gönderebilirim. Hangi kategoride ilginiz var?',
        'type': 'text',
        'status': 'delivered',
        'profile_id': 'asd',
        'timestamp': (datetime.now() - timedelta(minutes=10)).isoformat(),
        'ai_processed': True,
        'sentiment': 'positive',
        'intent': 'response',
        'priority': 'high'
    }
]

# Clear any existing invalid messages
def clear_invalid_messages():
    """Clear invalid messages from the store"""
    global mock_incoming_messages
    mock_incoming_messages = [msg for msg in mock_incoming_messages 
                            if msg.get('from_phone') and 
                               msg.get('message') and 
                               msg.get('from_phone') != "" and 
                               msg.get('message') != ""]

# Clear invalid messages on startup
clear_invalid_messages()
mock_campaigns = []
mock_templates = [
    {
        'id': 'template_1',
        'name': 'Welcome Message',
        'content': 'Merhaba {name}! Hoş geldiniz. Size nasıl yardımcı olabilirim? {manager} ben',
        'category': 'Potential Customer',
        'active': True,
        'created_at': datetime.now().isoformat()
    },
    {
        'id': 'template_2',
        'name': 'Promotion Message',
        'content': 'Merhaba {name}! Özel fırsatlarımızı kaçırmayın! {manager}',
        'category': 'Potential Customer',
        'active': True,
        'created_at': datetime.now().isoformat()
    },
    {
        'id': 'template_3',
        'name': 'Reminder Message',
        'content': 'Merhaba {name}! Randevunuzu hatırlatmak istiyoruz. {manager}',
        'category': 'Potential Customer',
        'active': True,
        'created_at': datetime.now().isoformat()
    },
    {
        'id': 'template_4',
        'name': 'Follow-up Message',
        'content': 'Merhaba {name}! Nasılsınız? Size nasıl yardımcı olabilirim? {manager}',
        'category': 'Old customer',
        'active': True,
        'created_at': datetime.now().isoformat()
    },
    {
        'id': 'template_5',
        'name': 'Special Offer',
        'content': 'Merhaba {name}! Sadece sizin için özel teklifimiz var. {manager}',
        'category': 'Old customer',
        'active': True,
        'created_at': datetime.now().isoformat()
    }
]

# Number categories - Empty for real-time data only
mock_number_categories = []

# Numbers data - Empty for real-time data only
mock_numbers = []

# Notification system
notifications = []

# Activity logs
mock_activity_logs = []
error_logs = []
system_logs = []

def add_notification(title, message, type='info'):
    """Add a new notification"""
    global notifications
    notification = {
        'id': str(len(notifications) + 1),
        'title': title,
        'message': message,
        'type': type,
        'read': False,
        'timestamp': datetime.now().isoformat()
    }
    notifications.insert(0, notification)
    
    # Keep only last 100 notifications
    if len(notifications) > 100:
        notifications = notifications[:100]
    
    return notification

def log_error(message, level='error'):
    """Log an error message"""
    global error_logs
    error_log = {
        'id': str(len(error_logs) + 1),
        'message': message,
        'level': level,
        'timestamp': datetime.now().isoformat(),
        'source': 'system'
    }
    error_logs.insert(0, error_log)
    
    # Keep only last 1000 error logs
    if len(error_logs) > 1000:
        error_logs = error_logs[:1000]

def log_activity(message, level='info'):
    """Log an activity message"""
    global system_logs, mock_activity_logs
    activity_log = {
        'id': str(len(system_logs) + 1),
        'title': 'System Activity',
        'message': message,
        'level': level,
        'timestamp': datetime.now().isoformat(),
        'source': 'activity'
    }
    system_logs.insert(0, activity_log)
    mock_activity_logs.insert(0, activity_log)
    
    # Keep only last 1000 system logs
    if len(system_logs) > 1000:
        system_logs = system_logs[:1000]
    if len(mock_activity_logs) > 1000:
        mock_activity_logs = mock_activity_logs[:1000]

def get_number_categories():
    """Get all number categories"""
    return mock_number_categories

def get_number_category(category_id):
    """Get a specific number category by ID"""
    for category in mock_number_categories:
        if category['id'] == category_id:
            return category
    return None

def add_number_category(name, description='', active=True):
    """Add a new number category"""
    global mock_number_categories
    category_id = f'cat_{len(mock_number_categories) + 1}'
    category = {
        'id': category_id,
        'name': name,
        'description': description,
        'active': active,
        'created_at': datetime.now().isoformat()
    }
    mock_number_categories.append(category)
    log_activity(f'Added number category: {name}')
    return category

def update_number_category(category_id, name=None, description=None, active=None):
    """Update a number category"""
    global mock_number_categories
    for category in mock_number_categories:
        if category['id'] == category_id:
            if name is not None:
                category['name'] = name
            if description is not None:
                category['description'] = description
            if active is not None:
                category['active'] = active
            log_activity(f'Updated number category: {category["name"]}')
            return category
    return None

def delete_number_category(category_id):
    """Delete a number category"""
    global mock_number_categories, mock_numbers
    # Check if category is being used by any numbers
    used_by_numbers = any(number.get('category_id') == category_id for number in mock_numbers)
    if used_by_numbers:
        return False, "Category is being used by numbers"
    
    for i, category in enumerate(mock_number_categories):
        if category['id'] == category_id:
            deleted_category = mock_number_categories.pop(i)
            log_activity(f'Deleted number category: {deleted_category["name"]}')
            return True, deleted_category
    return False, "Category not found"

def get_numbers_by_category(category_id):
    """Get all numbers in a specific category"""
    return [number for number in mock_numbers if number.get('category_id') == category_id]

def get_templates_by_category(category):
    """Get all templates in a specific category"""
    return [template for template in mock_templates if template.get('category') == category and template.get('active', True)]

def get_template_categories():
    """Get all template categories"""
    categories = set()
    for template in mock_templates:
        if template.get('active', True):
            categories.add(template.get('category', ''))
    return list(categories) 