"""
Templates API Routes
Handles all template-related endpoints
"""
from flask import Blueprint, request, jsonify
from datetime import datetime
import random

from models.data_store import mock_templates, add_notification, log_activity, log_error

# Create blueprint
templates_bp = Blueprint('templates', __name__, url_prefix='/api/templates')

@templates_bp.route('/', methods=['GET'])
def get_templates():
    """Get all templates"""
    try:
        return jsonify(mock_templates)
    except Exception as e:
        log_error(f"Error fetching templates: {str(e)}")
        return jsonify({'error': 'Failed to fetch templates'}), 500

@templates_bp.route('/', methods=['POST'])
def create_template():
    """Create a new template"""
    try:
        data = request.get_json()
        
        # Validate required fields
        if not data.get('name') or not data.get('content'):
            return jsonify({'error': 'Name and content are required'}), 400
        
        template = {
            'id': f"template_{len(mock_templates) + 1}",
            'name': data.get('name'),
            'category': data.get('category', 'General'),
            'content': data.get('content'),
            'active': data.get('active', True),
            'usage_count': 0,
            'created_at': datetime.now().isoformat(),
            'performance_score': random.randint(60, 95)
        }
        
        mock_templates.append(template)
        
        log_activity(f"Template '{template['name']}' created", 'info')
        add_notification("Template Created", f"Template '{template['name']}' has been created successfully", 'success')
        
        return jsonify({'success': True, 'template': template})
    except Exception as e:
        log_error(f"Error creating template: {str(e)}")
        return jsonify({'error': 'Failed to create template'}), 500

@templates_bp.route('/<template_id>', methods=['GET'])
def get_template(template_id):
    """Get a specific template"""
    try:
        template = next((t for t in mock_templates if t['id'] == template_id), None)
        if not template:
            return jsonify({'error': 'Template not found'}), 404
        return jsonify(template)
    except Exception as e:
        log_error(f"Error fetching template: {str(e)}")
        return jsonify({'error': 'Failed to fetch template'}), 500

@templates_bp.route('/<template_id>', methods=['PUT'])
def update_template(template_id):
    """Update a template"""
    try:
        template = next((t for t in mock_templates if t['id'] == template_id), None)
        if not template:
            return jsonify({'error': 'Template not found'}), 404
        
        data = request.get_json()
        template.update({
            'name': data.get('name', template['name']),
            'category': data.get('category', template['category']),
            'content': data.get('content', template['content']),
            'active': data.get('active', template['active'])
        })
        
        log_activity(f"Template '{template['name']}' updated", 'info')
        return jsonify({'success': True, 'template': template})
    except Exception as e:
        log_error(f"Error updating template: {str(e)}")
        return jsonify({'error': 'Failed to update template'}), 500

@templates_bp.route('/<template_id>', methods=['DELETE'])
def delete_template(template_id):
    """Delete a template"""
    try:
        template_index = next((i for i, t in enumerate(mock_templates) if t['id'] == template_id), None)
        if template_index is None:
            return jsonify({'error': 'Template not found'}), 404
        
        template = mock_templates.pop(template_index)
        log_activity(f"Template '{template['name']}' deleted", 'warning')
        
        return jsonify({'success': True})
    except Exception as e:
        log_error(f"Error deleting template: {str(e)}")
        return jsonify({'error': 'Failed to delete template'}), 500

@templates_bp.route('/import', methods=['POST'])
def import_templates():
    """Import multiple templates"""
    try:
        data = request.get_json()
        templates = data.get('templates', [])
        
        imported_count = 0
        for template_data in templates:
            if template_data.get('name') and template_data.get('content'):
                template = {
                    'id': f"template_{len(mock_templates) + imported_count + 1}",
                    'name': template_data.get('name'),
                    'category': template_data.get('category', 'General'),
                    'content': template_data.get('content'),
                    'active': template_data.get('active', True),
                    'usage_count': 0,
                    'created_at': datetime.now().isoformat(),
                    'performance_score': random.randint(60, 95)
                }
                mock_templates.append(template)
                imported_count += 1
        
        log_activity(f"Imported {imported_count} templates", 'info')
        add_notification("Templates Imported", f"Successfully imported {imported_count} templates", 'success')
        
        return jsonify({'success': True, 'imported_count': imported_count})
    except Exception as e:
        log_error(f"Error importing templates: {str(e)}")
        return jsonify({'error': 'Failed to import templates'}), 500

@templates_bp.route('/export', methods=['GET'])
def export_templates():
    """Export all templates"""
    try:
        export_data = {
            'timestamp': datetime.now().isoformat(),
            'templates': mock_templates,
            'total_count': len(mock_templates)
        }
        log_activity("Templates exported", 'info')
        return jsonify(export_data)
    except Exception as e:
        log_error(f"Error exporting templates: {str(e)}")
        return jsonify({'error': 'Failed to export templates'}), 500 