"""
Numbers API Routes
Handles all number-related endpoints
"""
from flask import Blueprint, request, jsonify
from datetime import datetime

from models.data_store import log_activity, log_error
from services.numbers_service import numbers_service
from services.categories_service import categories_service

# Phone validation moved to utils/phone_validation.py

# Create blueprint
numbers_bp = Blueprint('numbers', __name__, url_prefix='/api/numbers')

@numbers_bp.route('/', methods=['GET', 'POST'])
def handle_numbers():
    """Get all numbers or add a new number"""
    if request.method == 'GET':
        """Get all numbers"""
        try:
            numbers = numbers_service.get_all_numbers()
            return jsonify(numbers)
        except Exception as e:
            log_error(f"Error fetching numbers: {str(e)}")
            return jsonify({'error': 'Failed to fetch numbers'}), 500
    
    elif request.method == 'POST':
        """Add a new number"""
        try:
            data = request.get_json()
            
            if not data:
                return jsonify({'error': 'No data provided'}), 400
            
            new_number = numbers_service.add_number(data)
            return jsonify({'success': True, 'number': new_number})
            
        except ValueError as e:
            return jsonify({'error': str(e)}), 400
        except Exception as e:
            log_error(f"Error adding number: {str(e)}")
            return jsonify({'error': 'Failed to add number'}), 500

@numbers_bp.route('/upload', methods=['POST'])
def upload_numbers():
    """Upload numbers from Excel file"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Get parameters from form data
        name_format = request.form.get('name_format', 'name_surname')
        category_id = request.form.get('category_id')
        
        # Upload numbers using service
        result = numbers_service.upload_numbers_from_file(file, name_format, category_id)
        
        return jsonify({
            'success': True,
            **result
        })
        
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        log_error(f"Error uploading numbers: {str(e)}")
        return jsonify({'error': f'Failed to upload numbers: {str(e)}'}), 500

@numbers_bp.route('/<number_id>', methods=['DELETE'])
def delete_number(number_id):
    """Delete a number"""
    try:
        deleted_number = numbers_service.delete_number(number_id)
        return jsonify({'success': True})
    except ValueError as e:
        return jsonify({'error': str(e)}), 404
    except Exception as e:
        log_error(f"Error deleting number: {str(e)}")
        return jsonify({'error': 'Failed to delete number'}), 500

@numbers_bp.route('/<number_id>', methods=['PUT'])
def update_number(number_id):
    """Update a number"""
    try:
        data = request.get_json()
        updated_number = numbers_service.update_number(number_id, data)
        return jsonify({'success': True, 'number': updated_number})
    except ValueError as e:
        return jsonify({'error': str(e)}), 404
    except Exception as e:
        log_error(f"Error updating number: {str(e)}")
        return jsonify({'error': 'Failed to update number'}), 500

@numbers_bp.route('/clear', methods=['POST'])
def clear_numbers():
    """Clear all numbers"""
    try:
        count = numbers_service.clear_all_numbers()
        return jsonify({'success': True, 'cleared_count': count})
    except Exception as e:
        log_error(f"Error clearing numbers: {str(e)}")
        return jsonify({'error': 'Failed to clear numbers'}), 500

@numbers_bp.route('/', methods=['DELETE'])
def clear_all_numbers():
    """Clear all numbers (DELETE method for frontend compatibility)"""
    try:
        count = numbers_service.clear_all_numbers()
        return jsonify({'success': True, 'cleared_count': count})
    except Exception as e:
        log_error(f"Error clearing numbers: {str(e)}")
        return jsonify({'error': 'Failed to clear numbers'}), 500

# Category endpoints
@numbers_bp.route('/categories', methods=['GET'])
def get_categories():
    """Get all number categories"""
    try:
        categories = categories_service.get_all_categories()
        return jsonify({'success': True, 'categories': categories})
    except Exception as e:
        log_error(f"Error getting categories: {str(e)}")
        return jsonify({'error': 'Failed to get categories'}), 500

@numbers_bp.route('/categories', methods=['POST'])
def create_category():
    """Create a new number category"""
    try:
        data = request.get_json()
        category = categories_service.create_category(data)
        return jsonify({'success': True, 'category': category})
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        log_error(f"Error creating category: {str(e)}")
        return jsonify({'error': 'Failed to create category'}), 500

@numbers_bp.route('/categories/<category_id>', methods=['PUT'])
def update_category(category_id):
    """Update a number category"""
    try:
        data = request.get_json()
        category = categories_service.update_category(category_id, data)
        return jsonify({'success': True, 'category': category})
    except ValueError as e:
        return jsonify({'error': str(e)}), 404
    except Exception as e:
        log_error(f"Error updating category: {str(e)}")
        return jsonify({'error': 'Failed to update category'}), 500

@numbers_bp.route('/categories/<category_id>', methods=['DELETE'])
def delete_category(category_id):
    """Delete a number category"""
    try:
        result = categories_service.delete_category(category_id)
        return jsonify({'success': True, 'category': result})
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        log_error(f"Error deleting category: {str(e)}")
        return jsonify({'error': 'Failed to delete category'}), 500

@numbers_bp.route('/categories/<category_id>/numbers', methods=['GET'])
def get_numbers_by_category_endpoint(category_id):
    """Get all numbers in a specific category"""
    try:
        numbers = categories_service.get_numbers_by_category(category_id)
        return jsonify({'success': True, 'numbers': numbers})
    except Exception as e:
        log_error(f"Error getting numbers by category: {str(e)}")
        return jsonify({'error': 'Failed to get numbers by category'}), 500 