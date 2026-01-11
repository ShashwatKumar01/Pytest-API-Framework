"""
API Client Module
Provides reusable methods for making HTTP requests to the REST API
"""
import requests
from typing import Dict, Any, Optional


class APIClient:
    """Reusable API client for making HTTP requests"""
    
    def __init__(self, base_url: str, headers: Optional[Dict[str, str]] = None):
        """
        Initialize API client
        
        Args:
            base_url: Base URL of the API
            headers: Optional headers dictionary
        """
        self.base_url = base_url.rstrip('/')
        self.headers = headers or {}
        self.session = requests.Session()
        if self.headers:
            self.session.headers.update(self.headers)
    
    def get(self, endpoint: str, params: Optional[Dict] = None, **kwargs) -> requests.Response:
        """
        Perform GET request
        
        Args:
            endpoint: API endpoint (e.g., '/api/v1/Books')
            params: Query parameters
            **kwargs: Additional arguments for requests.get()
            
        Returns:
            Response object
        """
        url = f"{self.base_url}{endpoint}"
        return self.session.get(url, params=params, **kwargs)
    
    def post(self, endpoint: str, data: Optional[Dict[str, Any]] = None, 
             json: Optional[Dict[str, Any]] = None, **kwargs) -> requests.Response:
        """
        Perform POST request
        
        Args:
            endpoint: API endpoint
            data: Form data
            json: JSON payload
            **kwargs: Additional arguments for requests.post()
            
        Returns:
            Response object
        """
        url = f"{self.base_url}{endpoint}"
        return self.session.post(url, data=data, json=json, **kwargs)
    
    def put(self, endpoint: str, data: Optional[Dict[str, Any]] = None,
            json: Optional[Dict[str, Any]] = None, **kwargs) -> requests.Response:
        """
        Perform PUT request
        
        Args:
            endpoint: API endpoint
            data: Form data
            json: JSON payload
            **kwargs: Additional arguments for requests.put()
            
        Returns:
            Response object
        """
        url = f"{self.base_url}{endpoint}"
        return self.session.put(url, data=data, json=json, **kwargs)
    
    def delete(self, endpoint: str, **kwargs) -> requests.Response:
        """
        Perform DELETE request
        
        Args:
            endpoint: API endpoint
            **kwargs: Additional arguments for requests.delete()
            
        Returns:
            Response object
        """
        url = f"{self.base_url}{endpoint}"
        return self.session.delete(url, **kwargs)
