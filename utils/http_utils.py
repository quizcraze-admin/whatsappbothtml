"""
HTTP utilities for making API calls with retry mechanism
"""
import requests
import time
from typing import Optional, Dict, Any
from config.settings import Config

class HTTPClient:
    """HTTP client with retry mechanism for API calls"""
    
    def __init__(self, base_url: str = None, api_key: str = None, timeout: int = None):
        self.base_url = base_url or Config.WHATSAPP_API_URL
        self.api_key = api_key or Config.WHATSAPP_API_KEY
        self.timeout = timeout or Config.WHATSAPP_API_TIMEOUT
        self.session = requests.Session()
        self.session.headers.update({
            'x-api-key': self.api_key,
            'Content-Type': 'application/json'
        })
    
    def get(self, endpoint: str, params: Dict = None, max_retries: int = 3) -> Optional[Dict[str, Any]]:
        """Make GET request with retry mechanism"""
        url = f"{self.base_url}{endpoint}"
        
        for attempt in range(max_retries):
            try:
                response = self.session.get(url, params=params, timeout=self.timeout)
                if response.status_code == 200:
                    return response.json()
                elif response.status_code == 404:
                    return None
                else:
                    print(f"HTTP {response.status_code}: {response.text}")
                    if attempt == max_retries - 1:
                        return None
            except requests.exceptions.RequestException as e:
                print(f"Request failed (attempt {attempt + 1}/{max_retries}): {str(e)}")
                if attempt == max_retries - 1:
                    return None
                time.sleep(1)  # Wait before retry
        
        return None
    
    def post(self, endpoint: str, data: Dict = None, max_retries: int = 3) -> Optional[Dict[str, Any]]:
        """Make POST request with retry mechanism"""
        url = f"{self.base_url}{endpoint}"
        
        for attempt in range(max_retries):
            try:
                response = self.session.post(url, json=data, timeout=self.timeout)
                if response.status_code in [200, 201]:
                    return response.json()
                else:
                    print(f"HTTP {response.status_code}: {response.text}")
                    if attempt == max_retries - 1:
                        return None
            except requests.exceptions.RequestException as e:
                print(f"Request failed (attempt {attempt + 1}/{max_retries}): {str(e)}")
                if attempt == max_retries - 1:
                    return None
                time.sleep(1)  # Wait before retry
        
        return None

# Global HTTP client instance
whatsapp_client = HTTPClient() 