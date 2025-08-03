"""
Backup service for system backup and restore operations
"""
from typing import Dict, Any, Optional
from datetime import datetime

from models.data_store import mock_profiles, log_activity, add_notification
from utils.file_utils import create_backup_filename, write_json_file, read_json_file
from utils.time_utils import get_current_timestamp

class BackupService:
    """Service for system backup and restore operations"""
    
    def __init__(self):
        self.backup_dir = 'backups'
    
    def create_backup(self) -> Optional[Dict[str, Any]]:
        """Create system backup"""
        try:
            # Get current settings
            from services.settings_service import SettingsService
            settings_service = SettingsService()
            current_settings = settings_service.get_settings()
            
            # Create backup data
            backup_data = {
                'timestamp': get_current_timestamp(),
                'version': '1.0',
                'profiles': mock_profiles.copy(),
                'settings': current_settings,
                'backup_type': 'full',
                'description': 'System backup created automatically'
            }
            
            # Create backup filename
            filename = create_backup_filename('whatsapp_bot_backup')
            filepath = f"{self.backup_dir}/{filename}"
            
            # Save backup to file
            success = write_json_file(filepath, backup_data)
            if success:
                log_activity(f"System backup created: {filename}", 'info')
                add_notification("Backup Created", f"System backup saved as {filename}", 'success')
                
                return {
                    'success': True,
                    'backup': backup_data,
                    'filename': filename,
                    'filepath': filepath
                }
            else:
                log_activity("Failed to save backup file", 'error')
                return None
                
        except Exception as e:
            log_activity(f"Error creating backup: {str(e)}", 'error')
            return None
    
    def restore_backup(self, backup_data: Dict[str, Any]) -> bool:
        """Restore system from backup"""
        try:
            # Validate backup format
            if not backup_data.get('timestamp') or not backup_data.get('version'):
                log_activity("Invalid backup format", 'error')
                return False
            
            # Restore profiles
            if 'profiles' in backup_data:
                mock_profiles.clear()
                mock_profiles.extend(backup_data['profiles'])
                log_activity(f"Restored {len(backup_data['profiles'])} profiles", 'info')
            
            # Restore settings
            if 'settings' in backup_data:
                from services.settings_service import SettingsService
                settings_service = SettingsService()
                success = settings_service.save_settings(backup_data['settings'])
                if success:
                    log_activity("Settings restored successfully", 'info')
                else:
                    log_activity("Failed to restore settings", 'error')
            
            log_activity(f"System restored from backup (timestamp: {backup_data['timestamp']})", 'info')
            add_notification("Backup Restored", "System has been restored from backup", 'success')
            
            return True
            
        except Exception as e:
            log_activity(f"Error restoring backup: {str(e)}", 'error')
            return False
    
    def load_backup_from_file(self, filepath: str) -> Optional[Dict[str, Any]]:
        """Load backup data from file"""
        try:
            backup_data = read_json_file(filepath)
            if backup_data and backup_data.get('timestamp'):
                log_activity(f"Backup loaded from file: {filepath}", 'info')
                return backup_data
            else:
                log_activity(f"Invalid backup file: {filepath}", 'error')
                return None
                
        except Exception as e:
            log_activity(f"Error loading backup file {filepath}: {str(e)}", 'error')
            return None
    
    def get_backup_info(self, backup_data: Dict[str, Any]) -> Dict[str, Any]:
        """Get information about a backup"""
        try:
            timestamp = backup_data.get('timestamp', '')
            profiles_count = len(backup_data.get('profiles', []))
            settings_count = len(backup_data.get('settings', {}))
            version = backup_data.get('version', 'unknown')
            
            return {
                'timestamp': timestamp,
                'version': version,
                'profiles_count': profiles_count,
                'settings_count': settings_count,
                'backup_type': backup_data.get('backup_type', 'unknown'),
                'description': backup_data.get('description', 'No description')
            }
            
        except Exception as e:
            log_activity(f"Error getting backup info: {str(e)}", 'error')
            return {}
    
    def validate_backup(self, backup_data: Dict[str, Any]) -> bool:
        """Validate backup data structure"""
        try:
            required_fields = ['timestamp', 'version', 'profiles', 'settings']
            
            for field in required_fields:
                if field not in backup_data:
                    log_activity(f"Backup validation failed: missing {field}", 'error')
                    return False
            
            # Check if profiles is a list
            if not isinstance(backup_data['profiles'], list):
                log_activity("Backup validation failed: profiles is not a list", 'error')
                return False
            
            # Check if settings is a dict
            if not isinstance(backup_data['settings'], dict):
                log_activity("Backup validation failed: settings is not a dict", 'error')
                return False
            
            log_activity("Backup validation successful", 'info')
            return True
            
        except Exception as e:
            log_activity(f"Error validating backup: {str(e)}", 'error')
            return False
    
    def create_export_backup(self, export_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Create backup for export purposes"""
        try:
            # Create export backup data
            export_backup = {
                'timestamp': get_current_timestamp(),
                'version': '1.0',
                'export_data': export_data,
                'backup_type': 'export',
                'description': 'Export backup for data transfer'
            }
            
            # Create backup filename
            filename = create_backup_filename('export_backup')
            filepath = f"{self.backup_dir}/{filename}"
            
            # Save backup to file
            success = write_json_file(filepath, export_backup)
            if success:
                log_activity(f"Export backup created: {filename}", 'info')
                return {
                    'success': True,
                    'backup': export_backup,
                    'filename': filename,
                    'filepath': filepath
                }
            else:
                log_activity("Failed to save export backup file", 'error')
                return None
                
        except Exception as e:
            log_activity(f"Error creating export backup: {str(e)}", 'error')
            return None 