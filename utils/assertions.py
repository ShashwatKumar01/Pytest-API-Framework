"""
Custom Assertions Module
Provides reusable assertion methods for API testing
"""
import json
from typing import Any, Dict, List


class APIAssertions:
    """Custom assertion methods for API response validation"""
    
    @staticmethod
    def assert_status_code(response, expected_status: int):
        """
        Assert response status code
        
        Args:
            response: requests.Response object
            expected_status: Expected HTTP status code
        """
        assert response.status_code == expected_status, \
            f"Expected status code {expected_status}, but got {response.status_code}. " \
            f"Response: {response.text}"
    
    @staticmethod
    def assert_response_time(response, max_time: float = 5.0):
        """
        Assert response time is within acceptable limit
        
        Args:
            response: requests.Response object
            max_time: Maximum acceptable response time in seconds
        """
        assert response.elapsed.total_seconds() < max_time, \
            f"Response time {response.elapsed.total_seconds()}s exceeds maximum {max_time}s"
    
    @staticmethod
    def assert_json_response(response):
        """
        Assert response is valid JSON
        
        Args:
            response: requests.Response object
            
        Returns:
            Parsed JSON data
        """
        try:
            return response.json()
        except json.JSONDecodeError:
            raise AssertionError(f"Response is not valid JSON: {response.text}")
    
    @staticmethod
    def assert_response_contains(response, key: str, value: Any = None):
        """
        Assert response JSON contains a specific key (and optionally value)
        
        Args:
            response: requests.Response object
            key: Key to check for
            value: Optional expected value
        """
        data = APIAssertions.assert_json_response(response)
        assert key in data, f"Response does not contain key '{key}'. Response: {data}"
        
        if value is not None:
            assert data[key] == value, \
                f"Expected {key}='{value}', but got '{data[key]}'"
    
    @staticmethod
    def assert_response_structure(response, expected_keys: List[str]):
        """
        Assert response contains all expected keys
        
        Args:
            response: requests.Response object
            expected_keys: List of keys that must be present
        """
        data = APIAssertions.assert_json_response(response)
        missing_keys = [key for key in expected_keys if key not in data]
        assert not missing_keys, \
            f"Response missing required keys: {missing_keys}. Response: {data}"
    
    @staticmethod
    def assert_list_response(response, min_items: int = 0):
        """
        Assert response is a list with minimum items
        
        Args:
            response: requests.Response object
            min_items: Minimum number of items expected
        """
        data = APIAssertions.assert_json_response(response)
        assert isinstance(data, list), f"Expected list response, got {type(data)}"
        assert len(data) >= min_items, \
            f"Expected at least {min_items} items, got {len(data)}"
    
    @staticmethod
    def assert_book_structure(book_data: Dict):
        """
        Assert book object has required structure
        
        Args:
            book_data: Book data dictionary
        """
        required_fields = ['id', 'title', 'description', 'pageCount']
        missing_keys = [key for key in required_fields if key not in book_data]
        assert not missing_keys, \
            f"Book data missing required keys: {missing_keys}. Book data: {book_data}"
