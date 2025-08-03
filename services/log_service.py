"""
Log service for managing system logs and exports
"""
import csv
import io
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta

from models.data_store import mock_activity_logs, log_activity, log_error
from utils.time_utils import get_days_ago, format_timestamp

class LogService:
    """Service for log management operations"""
    
    def __init__(self):
        self.logs = mock_activity_logs
    
    def get_logs(self, page: int = 1, per_page: int = 50, level: str = '') -> Dict[str, Any]:
        """Get paginated logs with optional level filtering"""
        try:
            # Get logs from the last 100 entries
            logs = self.logs[-100:] if len(self.logs) > 100 else self.logs.copy()
            
            # Filter by level if specified
            if level:
                logs = [log for log in logs if log.get('level') == level]
            
            # Pagination
            total = len(logs)
            start = (page - 1) * per_page
            end = start + per_page
            paginated_logs = logs[start:end]
            
            # Calculate stats
            stats = {
                'total_count': total,
                'error_count': len([l for l in logs if l['level'] == 'error']),
                'warning_count': len([l for l in logs if l['level'] == 'warning']),
                'info_count': len([l for l in logs if l['level'] == 'info']),
                'success_count': len([l for l in logs if l['level'] == 'success'])
            }
            
            return {
                'logs': paginated_logs,
                'pagination': {
                    'page': page,
                    'per_page': per_page,
                    'total': total,
                    'pages': (total + per_page - 1) // per_page
                },
                'stats': stats
            }
            
        except Exception as e:
            log_error(f"Error fetching logs: {str(e)}")
            return {'logs': [], 'pagination': {}, 'stats': {}}
    
    def export_logs(self, format_type: str = 'json', level: str = '', days: int = 7) -> Optional[Dict[str, Any]]:
        """Export logs in specified format"""
        try:
            # Get logs from the last N days
            cutoff_date = get_days_ago(days)
            logs = [log for log in self.logs if self._is_log_recent(log, cutoff_date)]
            
            # Filter by level if specified
            if level:
                logs = [log for log in logs if log.get('level') == level]
            
            # Create export data
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            
            if format_type == 'json':
                export_data = {
                    'export_timestamp': datetime.now().isoformat(),
                    'filter_level': level or 'all',
                    'total_logs': len(logs),
                    'logs': logs
                }
                filename = f"logs_export_{timestamp}.json"
                
            elif format_type == 'csv':
                # Convert to CSV format
                output = io.StringIO()
                writer = csv.writer(output)
                writer.writerow(['Timestamp', 'Level', 'Message', 'Source'])
                for log in logs:
                    writer.writerow([
                        log.get('timestamp', ''),
                        log.get('level', ''),
                        log.get('message', ''),
                        'system'
                    ])
                export_data = output.getvalue()
                filename = f"logs_export_{timestamp}.csv"
                
            else:  # txt
                export_lines = []
                for log in logs:
                    line = f"[{log.get('timestamp', '')}] [{log.get('level', '').upper()}] {log.get('message', '')}"
                    export_lines.append(line)
                export_data = '\n'.join(export_lines)
                filename = f"logs_export_{timestamp}.txt"
            
            log_activity(f"Logs exported: {filename} ({len(logs)} entries)", 'info')
            
            return {
                'success': True,
                'data': export_data,
                'filename': filename,
                'total_logs': len(logs)
            }
            
        except Exception as e:
            log_error(f"Error exporting logs: {str(e)}")
            return None
    
    def clear_logs(self, level: str = '', days: int = 0) -> Dict[str, Any]:
        """Clear logs based on criteria"""
        try:
            if level:
                # Clear logs of specific level
                original_count = len(self.logs)
                self.logs[:] = [log for log in self.logs if log.get('level') != level]
                cleared_count = original_count - len(self.logs)
                message = f"Cleared {cleared_count} {level} logs"
            elif days > 0:
                # Clear logs older than N days
                cutoff_date = get_days_ago(days)
                original_count = len(self.logs)
                self.logs[:] = [log for log in self.logs if self._is_log_recent(log, cutoff_date)]
                cleared_count = original_count - len(self.logs)
                message = f"Cleared {cleared_count} logs older than {days} days"
            else:
                # Clear all logs
                cleared_count = len(self.logs)
                self.logs.clear()
                message = f"Cleared all {cleared_count} logs"
            
            log_activity(message, 'warning')
            
            return {
                'success': True,
                'message': message,
                'cleared_count': cleared_count
            }
            
        except Exception as e:
            log_error(f"Error clearing logs: {str(e)}")
            return {'success': False, 'error': str(e)}
    
    def get_log_stats(self) -> Dict[str, Any]:
        """Get log statistics"""
        try:
            # Get logs from last 24 hours
            cutoff_date = get_days_ago(1)
            recent_logs = [log for log in self.logs if self._is_log_recent(log, cutoff_date)]
            
            stats = {
                'total_logs': len(self.logs),
                'recent_logs': len(recent_logs),
                'error_count': len([l for l in self.logs if l.get('level') == 'error']),
                'warning_count': len([l for l in self.logs if l.get('level') == 'warning']),
                'info_count': len([l for l in self.logs if l.get('level') == 'info']),
                'success_count': len([l for l in self.logs if l.get('level') == 'success']),
                'last_updated': datetime.now().isoformat()
            }
            
            return stats
            
        except Exception as e:
            log_error(f"Error getting log stats: {str(e)}")
            return {}
    
    def _is_log_recent(self, log: Dict[str, Any], cutoff_date: datetime) -> bool:
        """Check if log is recent compared to cutoff date"""
        try:
            log_timestamp = log.get('timestamp')
            if not log_timestamp:
                return False
            
            # Parse timestamp
            if isinstance(log_timestamp, str):
                log_date = datetime.fromisoformat(log_timestamp.replace('Z', '+00:00'))
            else:
                log_date = log_timestamp
            
            return log_date >= cutoff_date
            
        except Exception:
            return False 