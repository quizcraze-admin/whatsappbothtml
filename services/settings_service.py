"""
Settings service for managing bot configuration
"""
from typing import Dict, Any, Optional
from datetime import datetime

from config.settings import default_settings
from utils.file_utils import read_json_file, write_json_file
from models.data_store import log_activity, add_notification

class SettingsService:
    """Service for managing bot settings"""
    
    def __init__(self):
        self.settings_file = 'bot_settings.json'
        self.current_settings = self._load_settings()
    
    def _load_settings(self) -> Dict[str, Any]:
        """Load settings from file or use defaults"""
        try:
            saved_settings = read_json_file(self.settings_file)
            if saved_settings:
                # Merge with defaults to ensure all keys exist
                settings = default_settings.copy()
                settings.update(saved_settings)
                return settings
            else:
                return default_settings.copy()
        except Exception as e:
            log_activity(f"Error loading settings: {str(e)}", 'error')
            return default_settings.copy()
    
    def get_settings(self, active_manager: str = None) -> Dict[str, Any]:
        """Get current settings"""
        try:
            settings = self.current_settings.copy()
            
            # Update active manager if provided
            if active_manager:
                settings['active_manager'] = active_manager
            elif not settings.get('active_manager'):
                # Try to get active manager from connected profiles
                from models.data_store import mock_profiles
                connected_profiles = [p for p in mock_profiles if p.get('status') == 'connected']
                if connected_profiles:
                    settings['active_manager'] = connected_profiles[0]['name']
            
            return settings
            
        except Exception as e:
            log_activity(f"Error getting settings: {str(e)}", 'error')
            return default_settings.copy()
    
    def save_settings(self, new_settings: Dict[str, Any], active_manager: str = None) -> bool:
        """Save new settings"""
        try:
            # Update active manager if provided
            if active_manager:
                new_settings['active_manager'] = active_manager
            elif not new_settings.get('active_manager'):
                # Try to get active manager from connected profiles
                from models.data_store import mock_profiles
                connected_profiles = [p for p in mock_profiles if p.get('status') == 'connected']
                if connected_profiles:
                    new_settings['active_manager'] = connected_profiles[0]['name']
            
            # Validate required fields
            required_fields = ['min_wait', 'max_wait', 'break_after', 'break_random', 
                             'break_min', 'break_max', 'max_hourly', 'max_daily']
            
            for field in required_fields:
                if field not in new_settings:
                    new_settings[field] = default_settings.get(field, 0)
            
            # Save to file
            success = write_json_file(self.settings_file, new_settings)
            if success:
                self.current_settings = new_settings.copy()
                log_activity("Bot settings saved successfully", 'info')
                add_notification("Settings Saved", "Bot settings have been updated", 'success')
                return True
            else:
                log_activity("Failed to save settings", 'error')
                return False
                
        except Exception as e:
            log_activity(f"Error saving settings: {str(e)}", 'error')
            return False
    
    def reset_settings(self, active_manager: str = None) -> Dict[str, Any]:
        """Reset settings to defaults"""
        try:
            # Get active manager if not provided
            if not active_manager:
                from models.data_store import mock_profiles
                connected_profiles = [p for p in mock_profiles if p.get('status') == 'connected']
                if connected_profiles:
                    active_manager = connected_profiles[0]['name']
            
            # Create default settings with active manager
            default_settings_copy = default_settings.copy()
            if active_manager:
                default_settings_copy['active_manager'] = active_manager
            
            # Save defaults
            success = write_json_file(self.settings_file, default_settings_copy)
            if success:
                self.current_settings = default_settings_copy.copy()
                log_activity("Bot settings reset to defaults", 'info')
                add_notification("Settings Reset", "Bot settings have been reset to defaults", 'info')
                return default_settings_copy
            else:
                log_activity("Failed to reset settings", 'error')
                return default_settings.copy()
                
        except Exception as e:
            log_activity(f"Error resetting settings: {str(e)}", 'error')
            return default_settings.copy()
    
    def update_active_manager(self, manager_name: str) -> bool:
        """Update active manager in settings"""
        try:
            settings = self.current_settings.copy()
            settings['active_manager'] = manager_name
            
            success = write_json_file(self.settings_file, settings)
            if success:
                self.current_settings = settings
                log_activity(f"Active manager updated to: {manager_name}", 'info')
                return True
            else:
                log_activity("Failed to update active manager", 'error')
                return False
                
        except Exception as e:
            log_activity(f"Error updating active manager: {str(e)}", 'error')
            return False
    
    def get_setting(self, key: str, default: Any = None) -> Any:
        """Get a specific setting value"""
        return self.current_settings.get(key, default)
    
    def set_setting(self, key: str, value: Any) -> bool:
        """Set a specific setting value"""
        try:
            self.current_settings[key] = value
            success = write_json_file(self.settings_file, self.current_settings)
            if success:
                log_activity(f"Setting updated: {key} = {value}", 'info')
                return True
            else:
                log_activity(f"Failed to update setting: {key}", 'error')
                return False
                
        except Exception as e:
            log_activity(f"Error updating setting {key}: {str(e)}", 'error')
            return False 