"""
File utilities for JSON reading/writing operations
"""
import json
import os
from typing import Any, Dict, Optional
from datetime import datetime

def read_json_file(filepath: str) -> Optional[Dict[str, Any]]:
    """
    Read JSON file and return its content
    
    Args:
        filepath: Path to JSON file
        
    Returns:
        Dictionary with file content or None if failed
    """
    try:
        if not os.path.exists(filepath):
            return None
            
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"Error reading JSON file {filepath}: {str(e)}")
        return None

def write_json_file(filepath: str, data: Dict[str, Any], indent: int = 2) -> bool:
    """
    Write data to JSON file
    
    Args:
        filepath: Path to JSON file
        data: Data to write
        indent: JSON indentation
        
    Returns:
        True if successful, False otherwise
    """
    try:
        # Create directory if it doesn't exist
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=indent, ensure_ascii=False)
        return True
    except Exception as e:
        print(f"Error writing JSON file {filepath}: {str(e)}")
        return False

def create_backup_filename(prefix: str = "backup") -> str:
    """
    Create backup filename with timestamp
    
    Args:
        prefix: Filename prefix
        
    Returns:
        Formatted filename with timestamp
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"{prefix}_{timestamp}.json"

def safe_delete_file(filepath: str) -> bool:
    """
    Safely delete file if it exists
    
    Args:
        filepath: Path to file to delete
        
    Returns:
        True if successful or file doesn't exist, False if error
    """
    try:
        if os.path.exists(filepath):
            os.remove(filepath)
        return True
    except Exception as e:
        print(f"Error deleting file {filepath}: {str(e)}")
        return False 