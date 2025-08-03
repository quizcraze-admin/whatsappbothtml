"""
Template Categories API Routes
Handles all template category-related endpoints
"""
from flask import Blueprint, request, jsonify
from datetime import datetime
import random
import json
import os

from models.data_store import add_notification, log_activity, log_error

# Create blueprint
template_categories_bp = Blueprint('template_categories', __name__, url_prefix='/api/templates/categories/')

# Data file path
CATEGORIES_FILE = 'data/template_categories.json'

# Ensure data directory exists
os.makedirs('data', exist_ok=True)

def load_categories():
    """Load categories from file"""
    try:
        if os.path.exists(CATEGORIES_FILE):
            with open(CATEGORIES_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        else:
            # Default categories
            default_categories = [
                {
                    'id': 'category_1',
                    'name': 'Potential Customer',
                    'description': 'Templates for potential customers and new leads',
                    'active': True,
                    'created_at': datetime.now().isoformat(),
                    'template_count': 5
                },
                {
                    'id': 'category_2',
                    'name': 'Old Customer',
                    'description': 'Templates for existing and returning customers',
                    'active': True,
                    'created_at': datetime.now().isoformat(),
                    'template_count': 3
                }
            ]
            save_categories(default_categories)
            return default_categories
    except Exception as e:
        log_error(f"Error loading categories: {str(e)}")
        return []

def save_categories(categories):
    """Save categories to file"""
    try:
        with open(CATEGORIES_FILE, 'w', encoding='utf-8') as f:
            json.dump(categories, f, indent=2, ensure_ascii=False)
    except Exception as e:
        log_error(f"Error saving categories: {str(e)}")

# Load categories on startup
mock_categories = load_categories()

@template_categories_bp.route('', methods=['GET'])
def get_categories():
    """Get all template categories"""
    try:
        return jsonify(mock_categories)
    except Exception as e:
        log_error(f"Error fetching categories: {str(e)}")
        return jsonify({'error': 'Failed to fetch categories'}), 500

@template_categories_bp.route('', methods=['POST'])
def create_category():
    """Create a new template category"""
    try:
        data = request.get_json()
        
        # Validate required fields
        if not data.get('name'):
            return jsonify({'error': 'Category name is required'}), 400
        
        # Check if category name already exists
        if any(c.get('name') == data.get('name') for c in mock_categories):
            return jsonify({'error': 'Category name already exists'}), 400
        
        category = {
            'id': f"category_{len(mock_categories) + 1}",
            'name': data.get('name'),
            'description': data.get('description', ''),
            'active': data.get('active', True),
            'created_at': datetime.now().isoformat(),
            'template_count': 0
        }
        
        mock_categories.append(category)
        save_categories(mock_categories)
        
        log_activity(f"Template category '{category['name']}' created", 'info')
        add_notification("Category Created", f"Template category '{category['name']}' has been created", 'success')
        
        return jsonify({'success': True, 'category': category})
    except Exception as e:
        log_error(f"Error creating category: {str(e)}")
        return jsonify({'error': 'Failed to create category'}), 500

@template_categories_bp.route('/<category_id>/', methods=['GET'])
def get_category(category_id):
    """Get a specific template category"""
    try:
        category = next((c for c in mock_categories if c['id'] == category_id), None)
        if not category:
            return jsonify({'error': 'Category not found'}), 404
        return jsonify(category)
    except Exception as e:
        log_error(f"Error fetching category: {str(e)}")
        return jsonify({'error': 'Failed to fetch category'}), 500

@template_categories_bp.route('/<category_id>/', methods=['PUT'])
def update_category(category_id):
    """Update a template category"""
    try:
        category = next((c for c in mock_categories if c['id'] == category_id), None)
        if not category:
            return jsonify({'error': 'Category not found'}), 404
        
        data = request.get_json()
        
        # Check if new name conflicts with existing categories
        if data.get('name') and data.get('name') != category['name']:
            if any(c.get('name') == data.get('name') for c in mock_categories if c['id'] != category_id):
                return jsonify({'error': 'Category name already exists'}), 400
        
        category.update({
            'name': data.get('name', category['name']),
            'description': data.get('description', category['description']),
            'active': data.get('active', category['active'])
        })
        
        save_categories(mock_categories)
        
        log_activity(f"Template category '{category['name']}' updated", 'info')
        return jsonify({'success': True, 'category': category})
    except Exception as e:
        log_error(f"Error updating category: {str(e)}")
        return jsonify({'error': 'Failed to update category'}), 500

@template_categories_bp.route('/<category_id>/', methods=['DELETE'])
def delete_category(category_id):
    """Delete a template category"""
    try:
        category_index = next((i for i, c in enumerate(mock_categories) if c['id'] == category_id), None)
        if category_index is None:
            return jsonify({'error': 'Category not found'}), 404
        
        category = mock_categories.pop(category_index)
        save_categories(mock_categories)
        log_activity(f"Template category '{category['name']}' deleted", 'warning')
        
        return jsonify({'success': True})
    except Exception as e:
        log_error(f"Error deleting category: {str(e)}")
        return jsonify({'error': 'Failed to delete category'}), 500

@template_categories_bp.route('/<category_id>/templates/', methods=['GET'])
def get_category_templates(category_id):
    """Get templates for a specific category"""
    try:
        category = next((c for c in mock_categories if c['id'] == category_id), None)
        if not category:
            return jsonify({'error': 'Category not found'}), 404
        
        # Mock templates for this category
        templates = []
        if category['name'] == 'Potential Customer':
            templates = [
                {
                    'id': 'template_1',
                    'name': 'Welcome Message 1',
                    'content': 'Hi {name}, welcome to our service! We\'re excited to have you on board.',
                    'active': True
                },
                {
                    'id': 'template_2',
                    'name': 'Welcome Message 2',
                    'content': 'Hello {name}! Thank you for choosing us. We\'re here to help you succeed.',
                    'active': True
                },
                {
                    'id': 'template_3',
                    'name': 'Welcome Message 3',
                    'content': 'Welcome {name}! We\'re thrilled to have you join our community.',
                    'active': True
                },
                {
                    'id': 'template_4',
                    'name': 'Welcome Message 4',
                    'content': 'Hi {name}, thanks for signing up! We\'re looking forward to working with you.',
                    'active': True
                },
                {
                    'id': 'template_5',
                    'name': 'Welcome Message 5',
                    'content': 'Hello {name}! Welcome aboard. We\'re committed to your success.',
                    'active': True
                }
            ]
        elif category['name'] == 'Old Customer':
            templates = [
                {
                    'id': 'template_6',
                    'name': 'Follow-up Message 1',
                    'content': 'Hi {name}, we hope you\'re enjoying our service! How can we help you today?',
                    'active': True
                },
                {
                    'id': 'template_7',
                    'name': 'Follow-up Message 2',
                    'content': 'Hello {name}! We\'re checking in to see how everything is going.',
                    'active': True
                },
                {
                    'id': 'template_8',
                    'name': 'Follow-up Message 3',
                    'content': 'Hi {name}, thank you for being a valued customer! Is there anything you need?',
                    'active': True
                }
            ]
        
        return jsonify({
            'category': category,
            'templates': templates,
            'total_templates': len(templates)
        })
    except Exception as e:
        log_error(f"Error fetching category templates: {str(e)}")
        return jsonify({'error': 'Failed to fetch category templates'}), 500 