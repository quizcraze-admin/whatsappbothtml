"""
Categories Service
Handles all category-related business logic
"""
from models.data_store import get_number_categories, get_number_category, add_number_category, update_number_category, delete_number_category, get_numbers_by_category, log_activity, log_error

class CategoriesService:
    def __init__(self):
        pass
    
    def get_all_categories(self):
        """Get all number categories"""
        try:
            return get_number_categories()
        except Exception as e:
            log_error(f"Error getting categories: {str(e)}")
            raise
    
    def create_category(self, data):
        """Create a new number category"""
        try:
            name = data.get('name')
            description = data.get('description', '')
            active = data.get('active', True)
            
            if not name:
                raise ValueError('Category name is required')
            
            category = add_number_category(name, description, active)
            return category
            
        except Exception as e:
            log_error(f"Error creating category: {str(e)}")
            raise
    
    def update_category(self, category_id, data):
        """Update a number category"""
        try:
            name = data.get('name')
            description = data.get('description')
            active = data.get('active')
            
            category = update_number_category(category_id, name, description, active)
            if not category:
                raise ValueError('Category not found')
            
            return category
            
        except Exception as e:
            log_error(f"Error updating category: {str(e)}")
            raise
    
    def delete_category(self, category_id):
        """Delete a number category"""
        try:
            success, result = delete_number_category(category_id)
            if not success:
                raise ValueError(result)
            
            return result
            
        except Exception as e:
            log_error(f"Error deleting category: {str(e)}")
            raise
    
    def get_numbers_by_category(self, category_id):
        """Get all numbers in a specific category"""
        try:
            numbers = get_numbers_by_category(category_id)
            return numbers
            
        except Exception as e:
            log_error(f"Error getting numbers by category: {str(e)}")
            raise

# Global instance
categories_service = CategoriesService() 