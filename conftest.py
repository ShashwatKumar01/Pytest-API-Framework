"""
Pytest Configuration and Fixtures
Contains shared fixtures with different scopes for test execution
"""
import pytest
import os
from typing import Generator
from utils.api_client import APIClient
from utils.excel_reader import ExcelReader


# Base URL for the API
BASE_URL = "https://fakerestapi.azurewebsites.net"


# ==================== SESSION SCOPE FIXTURES ====================

@pytest.fixture(scope="session")
def base_url() -> str:
    """
    Session-scoped fixture providing base URL
    Created once per test session
    """
    return BASE_URL


@pytest.fixture(scope="session")
def api_headers() -> dict:
    """
    Session-scoped fixture providing default API headers
    Created once per test session
    """
    return {
        "Content-Type": "application/json",
        "Accept": "application/json"
    }


@pytest.fixture(scope="session")
def api_client(base_url: str, api_headers: dict) -> APIClient:
    """
    Session-scoped fixture providing API client instance
    Reused across all tests in the session
    """
    return APIClient(base_url=base_url, headers=api_headers)


@pytest.fixture(scope="session")
def excel_test_data_path() -> str:
    """
    Session-scoped fixture providing path to Excel test data file
    """
    return os.path.join(os.path.dirname(__file__), "testdata", "api_testdata.xlsx")


# ==================== MODULE SCOPE FIXTURES ====================

@pytest.fixture(scope="module")
def test_data(excel_test_data_path: str) -> list:
    """
    Module-scoped fixture loading test data from Excel
    Created once per test module
    """
    try:
        return ExcelReader.get_test_data_as_dicts(excel_test_data_path, "BooksData")
    except Exception as e:
        pytest.skip(f"Could not load test data: {e}")


def get_test_data_by_method(test_data: list, method: str) -> list:
    """
    Filter test data by HTTP method
    
    Args:
        test_data: List of test data dictionaries
        method: HTTP method (GET, POST, PUT, DELETE)
        
    Returns:
        Filtered list of test data
    """
    return [row for row in test_data if row.get("method", "").upper() == method.upper()]


def get_test_data_by_type(test_data: list, test_type: str) -> list:
    """
    Filter test data by test type (positive/negative)
    
    Args:
        test_data: List of test data dictionaries
        test_type: Test type (positive or negative)
        
    Returns:
        Filtered list of test data
    """
    return [row for row in test_data if row.get("test_type", "").lower() == test_type.lower()]


def get_test_data_by_name(test_data: list, test_case_name: str) -> dict:
    """
    Get test data by test case name
    
    Args:
        test_data: List of test data dictionaries
        test_case_name: Name of the test case
        
    Returns:
        Test data dictionary or None
    """
    for row in test_data:
        if row.get("test_case_name", "") == test_case_name:
            return row
    return None


def build_book_payload(row: dict) -> dict:
    """
    Build book payload from Excel row data
    
    Args:
        row: Dictionary containing Excel row data
        
    Returns:
        Book payload dictionary
    """
    payload = {}
    
    # Handle ID field (can be from 'id' or 'book_id' column)
    book_id = row.get("book_id") or row.get("id")
    if book_id is not None:
        try:
            payload["id"] = int(book_id) if book_id != "" else 0
        except (ValueError, TypeError):
            payload["id"] = 0
    
    # Handle title
    if row.get("title"):
        payload["title"] = str(row["title"]).strip()
    
    # Handle description
    if row.get("description"):
        payload["description"] = str(row["description"]).strip()
    
    # Handle pageCount (convert to int)
    page_count = row.get("pageCount")
    if page_count is not None and page_count != "":
        try:
            payload["pageCount"] = int(page_count)
        except (ValueError, TypeError):
            pass  # Skip if can't convert
    
    # Handle excerpt
    if row.get("excerpt"):
        payload["excerpt"] = str(row["excerpt"]).strip()
    
    # Handle publishDate
    if row.get("publishDate"):
        payload["publishDate"] = str(row["publishDate"]).strip()
    
    return payload


def get_endpoint_with_id(endpoint_template: str, book_id) -> str:
    """
    Replace {id} placeholder in endpoint with actual ID
    
    Args:
        endpoint_template: Endpoint template with {id} placeholder
        book_id: Book ID to replace (can be int or string)
        
    Returns:
        Endpoint with ID replaced
    """
    if book_id is None:
        return endpoint_template
    return endpoint_template.replace("{id}", str(book_id))


# ==================== FUNCTION SCOPE FIXTURES ====================

@pytest.fixture(scope="function")
def sample_book_data() -> dict:
    """
    Function-scoped fixture providing sample book data for testing
    Created fresh for each test function
    """
    return {
        "id": 0,  # API will assign ID
        "title": "Test Book Title",
        "description": "Test Book Description",
        "pageCount": 100,
        "excerpt": "Test excerpt",
        "publishDate": "2024-01-01T00:00:00"
    }


@pytest.fixture(scope="function")
def created_book_id(api_client: APIClient, sample_book_data: dict) -> Generator[int, None, None]:
    """
    Function-scoped fixture that creates a book and yields its ID
    Performs cleanup after test execution
    
    Args:
        api_client: API client instance
        sample_book_data: Sample book data dictionary
        
    Yields:
        Created book ID
    """
    # Setup: Create a book
    response = api_client.post("/api/v1/Books", json=sample_book_data)
    book_id = None
    
    if response.status_code in [200, 201]:
        book_data = response.json()
        book_id = book_data.get("id")
    
    yield book_id
    
    # Teardown: Clean up created book
    if book_id:
        try:
            api_client.delete(f"/api/v1/Books/{book_id}")
        except Exception:
            pass  # Ignore cleanup errors


@pytest.fixture(scope="function", autouse=True)
def test_setup_teardown():
    """
    Function-scoped fixture that runs before and after each test
    autouse=True means it runs automatically for all tests
    """
    # Setup code (runs before test)
    yield
    # Teardown code (runs after test)
    # Add any common cleanup logic here if needed


# ==================== UTILITY FIXTURES ====================

@pytest.fixture
def invalid_book_id() -> int:
    """
    Fixture providing an invalid book ID for negative testing
    Using a very large number that likely doesn't exist
    """
    return 999999


@pytest.fixture
def empty_payload() -> dict:
    """
    Fixture providing empty payload for negative testing
    """
    return {}


@pytest.fixture
def invalid_payload() -> dict:
    """
    Fixture providing invalid payload structure for negative testing
    """
    return {
        "invalidField": "invalidValue"
    }
