"""
Message Builder Utilities
Handles message content generation and template processing
"""
import random
from models.data_store import get_templates_by_category, log_error

def generate_message_content(template_category, number, profile=None):
    """Generate message content based on template category"""
    try:
        # Get templates from the database
        templates = get_templates_by_category(template_category)
        
        if templates:
            # Select a random template from the category
            template = random.choice(templates)
            
            # Replace placeholders with actual data
            content = template['content']
            
            # Replace {name} placeholder with actual name
            if '{name}' in content:
                content = content.replace('{name}', number.get('name', 'Kullanıcı'))
            
            # Replace {manager} placeholder with profile name if available
            if '{manager}' in content:
                manager_name = profile['name'] if profile and 'name' in profile else 'Yönetici'
                content = content.replace('{manager}', manager_name)
            
            # Replace {phone} placeholder with actual phone
            if '{phone}' in content:
                content = content.replace('{phone}', number.get('phone', ''))
            
            return content
        else:
            # Fallback message if no templates found
            log_error(f"No templates found for category: {template_category}")
            return f"Merhaba {number.get('name', 'Kullanıcı')}! Bu bir test mesajıdır."
            
    except Exception as e:
        log_error(f"Error generating message content: {str(e)}")
        # Return a safe fallback message
        return f"Merhaba {number.get('name', 'Kullanıcı')}! Bu bir test mesajıdır."

def replace_placeholders(content, data):
    """Replace placeholders in message content with actual data"""
    try:
        # Common placeholders
        placeholders = {
            '{name}': data.get('name', ''),
            '{phone}': data.get('phone', ''),
            '{email}': data.get('email', ''),
            '{company}': data.get('company', ''),
            '{date}': data.get('date', ''),
            '{time}': data.get('time', '')
        }
        
        # Replace all placeholders
        for placeholder, value in placeholders.items():
            content = content.replace(placeholder, str(value))
        
        return content
        
    except Exception as e:
        log_error(f"Error replacing placeholders: {str(e)}")
        return content

def validate_message_content(content):
    """Validate message content for length and content"""
    try:
        if not content or len(content.strip()) == 0:
            return False, "Message content cannot be empty"
        
        if len(content) > 4096:  # WhatsApp message limit
            return False, "Message content is too long (max 4096 characters)"
        
        # Add more validation rules as needed
        return True, "Message content is valid"
        
    except Exception as e:
        log_error(f"Error validating message content: {str(e)}")
        return False, f"Validation error: {str(e)}" 