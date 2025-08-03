"""
Proxy API Routes
Handles all proxy-related endpoints
"""
from flask import Blueprint, request, jsonify
from datetime import datetime
import random

from models.data_store import add_notification, log_activity, log_error

# Create blueprint
proxy_bp = Blueprint('proxy', __name__, url_prefix='/api/proxies')

# Mock proxy data - in real app this would be in database
mock_proxies = [
    {
        'id': 'proxy_1',
        'name': 'Default HTTP Proxy',
        'type': 'http',
        'host': 'proxy1.example.com',
        'port': 8080,
        'timeout': 30,
        'username': None,
        'password': None,
        'active': True,
        'created_at': datetime.now().isoformat(),
        'last_used': None,
        'usage_count': 0
    },
    {
        'id': 'proxy_2',
        'name': 'Secure HTTPS Proxy',
        'type': 'https',
        'host': 'proxy2.example.com',
        'port': 8443,
        'timeout': 45,
        'username': 'user1',
        'password': 'pass123',
        'active': True,
        'created_at': datetime.now().isoformat(),
        'last_used': None,
        'usage_count': 0
    },
    {
        'id': 'proxy_3',
        'name': 'SOCKS5 Proxy',
        'type': 'socks5',
        'host': 'proxy3.example.com',
        'port': 1080,
        'timeout': 60,
        'username': None,
        'password': None,
        'active': False,
        'created_at': datetime.now().isoformat(),
        'last_used': None,
        'usage_count': 0
    }
]

@proxy_bp.route('/', methods=['GET'])
def get_proxies():
    """Get all proxies"""
    try:
        return jsonify(mock_proxies)
    except Exception as e:
        log_error(f"Error fetching proxies: {str(e)}")
        return jsonify({'error': 'Failed to fetch proxies'}), 500

@proxy_bp.route('/', methods=['POST'])
def create_proxy():
    """Create a new proxy"""
    try:
        data = request.get_json()
        
        # Validate required fields
        if not data.get('name') or not data.get('host') or not data.get('port'):
            return jsonify({'error': 'Name, host, and port are required'}), 400
        
        # Check if proxy name already exists
        if any(p.get('name') == data.get('name') for p in mock_proxies):
            return jsonify({'error': 'Proxy name already exists'}), 400
        
        proxy = {
            'id': f"proxy_{len(mock_proxies) + 1}",
            'name': data.get('name'),
            'type': data.get('type', 'http'),
            'host': data.get('host'),
            'port': data.get('port'),
            'timeout': data.get('timeout', 30),
            'username': data.get('username'),
            'password': data.get('password'),
            'active': data.get('active', True),
            'created_at': datetime.now().isoformat(),
            'last_used': None,
            'usage_count': 0
        }
        
        mock_proxies.append(proxy)
        
        log_activity(f"Proxy '{proxy['name']}' created", 'info')
        add_notification("Proxy Created", f"Proxy '{proxy['name']}' has been created successfully", 'success')
        
        return jsonify({'success': True, 'proxy': proxy})
    except Exception as e:
        log_error(f"Error creating proxy: {str(e)}")
        return jsonify({'error': 'Failed to create proxy'}), 500

@proxy_bp.route('/<proxy_id>', methods=['GET'])
def get_proxy(proxy_id):
    """Get a specific proxy"""
    try:
        proxy = next((p for p in mock_proxies if p['id'] == proxy_id), None)
        if not proxy:
            return jsonify({'error': 'Proxy not found'}), 404
        return jsonify(proxy)
    except Exception as e:
        log_error(f"Error fetching proxy: {str(e)}")
        return jsonify({'error': 'Failed to fetch proxy'}), 500

@proxy_bp.route('/<proxy_id>', methods=['PUT'])
def update_proxy(proxy_id):
    """Update a proxy"""
    try:
        proxy = next((p for p in mock_proxies if p['id'] == proxy_id), None)
        if not proxy:
            return jsonify({'error': 'Proxy not found'}), 404
        
        data = request.get_json()
        proxy.update({
            'name': data.get('name', proxy['name']),
            'type': data.get('type', proxy['type']),
            'host': data.get('host', proxy['host']),
            'port': data.get('port', proxy['port']),
            'timeout': data.get('timeout', proxy['timeout']),
            'username': data.get('username', proxy['username']),
            'password': data.get('password', proxy['password']),
            'active': data.get('active', proxy['active'])
        })
        
        log_activity(f"Proxy '{proxy['name']}' updated", 'info')
        return jsonify({'success': True, 'proxy': proxy})
    except Exception as e:
        log_error(f"Error updating proxy: {str(e)}")
        return jsonify({'error': 'Failed to update proxy'}), 500

@proxy_bp.route('/<proxy_id>', methods=['DELETE'])
def delete_proxy(proxy_id):
    """Delete a proxy"""
    try:
        proxy_index = next((i for i, p in enumerate(mock_proxies) if p['id'] == proxy_id), None)
        if proxy_index is None:
            return jsonify({'error': 'Proxy not found'}), 404
        
        proxy = mock_proxies.pop(proxy_index)
        log_activity(f"Proxy '{proxy['name']}' deleted", 'warning')
        
        return jsonify({'success': True})
    except Exception as e:
        log_error(f"Error deleting proxy: {str(e)}")
        return jsonify({'error': 'Failed to delete proxy'}), 500

@proxy_bp.route('/<proxy_id>/test', methods=['POST'])
def test_proxy(proxy_id):
    """Test proxy connection"""
    try:
        proxy = next((p for p in mock_proxies if p['id'] == proxy_id), None)
        if not proxy:
            return jsonify({'error': 'Proxy not found'}), 404
        
        # Simulate proxy test
        test_success = random.random() > 0.2  # 80% success rate
        response_time = random.randint(100, 2000)  # 100-2000ms
        
        if test_success:
            log_activity(f"Proxy '{proxy['name']}' test successful", 'success')
            return jsonify({
                'success': True,
                'message': 'Proxy connection successful',
                'response_time': response_time,
                'status': 'connected'
            })
        else:
            log_activity(f"Proxy '{proxy['name']}' test failed", 'error')
            return jsonify({
                'success': False,
                'message': 'Proxy connection failed',
                'response_time': response_time,
                'status': 'failed'
            })
    except Exception as e:
        log_error(f"Error testing proxy: {str(e)}")
        return jsonify({'error': 'Failed to test proxy'}), 500 