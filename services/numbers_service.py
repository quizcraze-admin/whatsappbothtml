"""
Numbers Service
Handles all number-related business logic
"""
from datetime import datetime
from models.data_store import mock_numbers, add_notification, log_activity, log_error, get_number_category
from utils.phone_validation import is_valid_phone_number, normalize_phone_number
from utils.excel_parser import parse_excel_file, parse_csv_file

class NumbersService:
    def __init__(self):
        pass
    
    def get_all_numbers(self):
        """Get all numbers"""
        try:
            return mock_numbers
        except Exception as e:
            log_error(f"Error fetching numbers: {str(e)}")
            raise
    
    def add_number(self, data):
        """Add a new number"""
        try:
            name = data.get('name', '').strip()
            phone = data.get('phone', '').strip()
            note = data.get('note', '').strip()
            category_id = data.get('category_id')
            
            if not name or not phone:
                raise ValueError('Name and phone number are required')
            
            # Validate category if provided
            if category_id and not get_number_category(category_id):
                raise ValueError('Invalid category ID')
            
            # Clean and normalize phone number
            phone_clean = normalize_phone_number(phone)
            
            # Validate phone number
            if not is_valid_phone_number(phone_clean):
                raise ValueError('Invalid phone number format')
            
            # Check if number already exists
            if any(n.get('phone') == phone_clean for n in mock_numbers):
                raise ValueError('Phone number already exists')
            
            # Create new number
            new_number = {
                'id': f"number_{len(mock_numbers) + 1}",
                'name': name,
                'phone': phone_clean,
                'normalized_phone': phone_clean,
                'status': 'active',
                'verified': False,
                'created_at': datetime.now().isoformat(),
                'last_used': None,
                'message_count': 0,
                'note': note,
                'source': 'manual_add',
                'category_id': category_id
            }
            
            mock_numbers.append(new_number)
            
            log_activity(f"Number {phone_clean} added manually", 'info')
            add_notification("Number Added", f"Successfully added {name} ({phone_clean})", 'success')
            
            return new_number
            
        except Exception as e:
            log_error(f"Error adding number: {str(e)}")
            raise
    
    def update_number(self, number_id, data):
        """Update a number"""
        try:
            # Try to find by ID first, then by phone number
            number = next((n for n in mock_numbers if n['id'] == number_id or n['phone'] == number_id), None)
            if not number:
                raise ValueError('Number not found')
            
            # Update basic fields
            if 'name' in data:
                number['name'] = data['name']
            if 'phone' in data:
                number['phone'] = data['phone']
            if 'note' in data:
                number['note'] = data['note']
            if 'verified' in data:
                number['verified'] = data['verified']
            if 'category_id' in data:
                # Validate category if provided
                if data['category_id'] and not get_number_category(data['category_id']):
                    raise ValueError('Invalid category ID')
                number['category_id'] = data['category_id']
            
            log_activity(f"Number {number['phone']} updated", 'info')
            return number
            
        except Exception as e:
            log_error(f"Error updating number: {str(e)}")
            raise
    
    def delete_number(self, number_id):
        """Delete a number"""
        try:
            # Try to find by ID first, then by phone number
            number_index = next((i for i, n in enumerate(mock_numbers) if n['id'] == number_id or n['phone'] == number_id), None)
            if number_index is None:
                raise ValueError('Number not found')
            
            number = mock_numbers.pop(number_index)
            log_activity(f"Number {number['phone']} deleted", 'warning')
            
            return number
            
        except Exception as e:
            log_error(f"Error deleting number: {str(e)}")
            raise
    
    def clear_all_numbers(self):
        """Clear all numbers"""
        try:
            count = len(mock_numbers)
            mock_numbers.clear()
            
            log_activity(f"Cleared {count} numbers", 'warning')
            add_notification("Numbers Cleared", f"All {count} numbers have been cleared", 'warning')
            
            return count
            
        except Exception as e:
            log_error(f"Error clearing numbers: {str(e)}")
            raise
    
    def upload_numbers_from_file(self, file, name_format='name_surname', category_id=None):
        """Upload numbers from Excel or CSV file"""
        try:
            # Check file extension
            supported_extensions = ('.xlsx', '.xls', '.csv')
            if not file.filename.lower().endswith(supported_extensions):
                raise ValueError(f'Only Excel and CSV files {supported_extensions} are supported')
            
            # Parse file based on extension
            file_extension = file.filename.lower()
            data_rows = []
            
            if file_extension.endswith(('.xlsx', '.xls')):
                data_rows = parse_excel_file(file)
            elif file_extension.endswith('.csv'):
                data_rows = parse_csv_file(file)
            
            if not data_rows:
                raise ValueError('File is empty or has no data rows')
            
            uploaded_count = 0
            invalid_numbers = []
            
            # Process each data row
            for row_data in data_rows:
                try:
                    # Get name and phone from row data
                    row_index = row_data['row']
                    name = row_data['name']
                    phone = row_data['phone']
                    
                    if not name or not phone:
                        invalid_numbers.append({
                            'row': row_index,
                            'name': name,
                            'phone': phone,
                            'error': 'Missing name or phone number'
                        })
                        continue
                    
                    # Clean and validate phone number
                    phone_clean = normalize_phone_number(phone)
                    
                    if not is_valid_phone_number(phone_clean):
                        invalid_numbers.append({
                            'row': row_index,
                            'name': name,
                            'phone': phone,
                            'error': f'Invalid phone number format: {phone_clean}'
                        })
                        continue
                    
                    # Format name according to preference
                    formatted_name = self._format_name(name, name_format)
                    
                    # Validate category if provided
                    if category_id and not get_number_category(category_id):
                        invalid_numbers.append({
                            'row': row_index,
                            'name': name,
                            'phone': phone,
                            'error': f'Invalid category ID: {category_id}'
                        })
                        continue
                    
                    # Check if number already exists
                    if not any(n.get('phone') == phone_clean for n in mock_numbers):
                        number = {
                            'id': f"number_{len(mock_numbers) + uploaded_count + 1}",
                            'name': formatted_name,
                            'phone': phone_clean,
                            'normalized_phone': phone_clean,
                            'status': 'active',
                            'verified': False,
                            'created_at': datetime.now().isoformat(),
                            'last_used': None,
                            'message_count': 0,
                            'note': '',
                            'source': 'excel_upload',
                            'category_id': category_id
                        }
                        mock_numbers.append(number)
                        uploaded_count += 1
                    else:
                        invalid_numbers.append({
                            'row': row_index,
                            'name': name,
                            'phone': phone,
                            'error': 'Phone number already exists'
                        })
                        
                except Exception as e:
                    invalid_numbers.append({
                        'row': row_index,
                        'name': name,
                        'phone': phone,
                        'error': f'Processing error: {str(e)}'
                    })
            
            log_activity(f"Uploaded {uploaded_count} numbers from file", 'info')
            add_notification("Numbers Uploaded", f"Successfully uploaded {uploaded_count} numbers", 'success')
            
            return {
                'uploaded_count': uploaded_count,
                'valid_numbers': uploaded_count,
                'total_numbers': len(mock_numbers),
                'invalid_numbers': invalid_numbers
            }
            
        except Exception as e:
            log_error(f"Error uploading numbers: {str(e)}")
            raise
    
    def _format_name(self, name, name_format):
        """Format name according to preference"""
        if name_format == 'surname_name':
            # If name is in "Surname Name" format, convert to "Name Surname"
            name_parts = name.split()
            if len(name_parts) >= 2:
                return f"{name_parts[-1]} {' '.join(name_parts[:-1])}"
            else:
                return name
        else:
            # Keep as "Name Surname" format (default)
            return name

# Global instance
numbers_service = NumbersService() 