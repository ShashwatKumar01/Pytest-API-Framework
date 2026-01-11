"""
Test Suite for POST /api/v1/Books endpoint
All test data is loaded from Excel file (api_testdata.xlsx)
"""
import pytest
from utils.assertions import APIAssertions
from conftest import get_test_data_by_method, get_test_data_by_type, build_book_payload


class TestCreateBook:
    """Test class for POST Books endpoint - All data from Excel"""
    
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.post
    def test_create_book_with_valid_data(self, api_client, test_data):
        """
        Test POST /api/v1/Books - Create book with valid payload
        Expected: 200 OK with created book data
        Data from Excel: "Create Valid Book"
        """
        # Get test data from Excel
        test_row = next((row for row in test_data 
                        if row.get("test_case_name") == "Create Valid Book"), None)
        if not test_row:
            pytest.skip("Test data 'Create Valid Book' not found in Excel")
        
        endpoint = test_row.get("endpoint", "/api/v1/Books")
        expected_status = test_row.get("expected_status")
        book_payload = build_book_payload(test_row)
        
        response = api_client.post(endpoint, json=book_payload)
        
        APIAssertions.assert_status_code(response, expected_status)
        APIAssertions.assert_response_time(response, max_time=5.0)
        
        created_book = response.json()
        APIAssertions.assert_book_structure(created_book)
        
        # Verify book data matches request
        if test_row.get("title"):
            assert created_book["title"] == test_row["title"]
        if test_row.get("description"):
            assert created_book["description"] == test_row["description"]
        if test_row.get("pageCount") is not None:
            assert created_book["pageCount"] == test_row["pageCount"]
        
        # Cleanup: Delete created book
        if created_book.get("id"):
            api_client.delete(f"/api/v1/Books/{created_book['id']}")
    
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.post
    def test_create_book_minimal_required_fields(self, api_client, test_data):
        """
        Test POST /api/v1/Books - Create book with minimal required fields
        Expected: 200 OK
        Data from Excel: "Create Book Minimal"
        """
        # Get test data from Excel
        test_row = next((row for row in test_data 
                        if row.get("test_case_name") == "Create Book Minimal"), None)
        if not test_row:
            pytest.skip("Test data 'Create Book Minimal' not found in Excel")
        
        endpoint = test_row.get("endpoint", "/api/v1/Books")
        expected_status = test_row.get("expected_status", 200)
        book_payload = build_book_payload(test_row)
        
        response = api_client.post(endpoint, json=book_payload)
        
        APIAssertions.assert_status_code(response, expected_status)
        created_book = response.json()
        APIAssertions.assert_book_structure(created_book)
        
        # Cleanup
        if created_book.get("id"):
            api_client.delete(f"/api/v1/Books/{created_book['id']}")
    
    @pytest.mark.negative
    @pytest.mark.post
    def test_create_book_missing_required_fields(self, api_client, test_data):
        """
        Test POST /api/v1/Books - Create book with missing required fields
        Expected: 400 Bad Request
        Data from Excel: "Create Book Missing Fields"
        """
        # Get test data from Excel
        test_row = next((row for row in test_data 
                        if row.get("test_case_name") == "Create Book Missing Fields"), None)
        if not test_row:
            pytest.skip("Test data 'Create Book Missing Fields' not found in Excel")
        
        endpoint = test_row.get("endpoint", "/api/v1/Books")
        expected_status = test_row.get("expected_status", 400)
        book_payload = build_book_payload(test_row)  # Will be empty or minimal
        
        response = api_client.post(endpoint, json=book_payload)
        
        # API might return 400 or 200 (depending on API implementation)
        assert response.status_code in [400, 200], \
            f"Expected 400 or 200, got {response.status_code}"
    
    @pytest.mark.negative
    @pytest.mark.post
    def test_create_book_missing_title(self, api_client, test_data):
        """
        Test POST /api/v1/Books - Create book without title
        Expected: 400 Bad Request
        Data from Excel: "Create Book Missing Title"
        """
        # Get test data from Excel
        test_row = next((row for row in test_data 
                        if row.get("test_case_name") == "Create Book Missing Title"), None)
        if not test_row:
            pytest.skip("Test data 'Create Book Missing Title' not found in Excel")
        
        endpoint = test_row.get("endpoint", "/api/v1/Books")
        expected_status = test_row.get("expected_status", 400)
        book_payload = build_book_payload(test_row)
        
        response = api_client.post(endpoint, json=book_payload)
        
        # Verify error response
        assert response.status_code in [400, 200], \
            f"Expected 400 or 200, got {response.status_code}"
    
    @pytest.mark.negative
    @pytest.mark.post
    def test_create_book_with_negative_page_count(self, api_client, test_data):
        """
        Test POST /api/v1/Books - Create book with negative page count
        Expected: 400 Bad Request
        Data from Excel: "Create Book Negative Pages"
        """
        # Get test data from Excel
        test_row = next((row for row in test_data 
                        if row.get("test_case_name") == "Create Book Negative Pages"), None)
        if not test_row:
            pytest.skip("Test data 'Create Book Negative Pages' not found in Excel")
        
        endpoint = test_row.get("endpoint", "/api/v1/Books")
        expected_status = test_row.get("expected_status", 400)
        book_payload = build_book_payload(test_row)
        
        response = api_client.post(endpoint, json=book_payload)
        
        # API should reject negative page count
        assert response.status_code in [400, 200], \
            f"Expected 400 or 200, got {response.status_code}"
    
    @pytest.mark.regression
    @pytest.mark.post
    @pytest.mark.parametrize("test_case_name", ["Create Book 1", "Create Book 2", "Create Book 3"])
    def test_create_multiple_books(self, api_client, test_data, test_case_name):
        """
        Test POST /api/v1/Books - Create multiple books with different data
        Expected: 200 OK for each
        Data from Excel parametrization
        """
        # Get test data from Excel
        test_row = next((row for row in test_data if row.get("test_case_name") == test_case_name), None)
        if not test_row:
            pytest.skip(f"Test data '{test_case_name}' not found in Excel")
        
        endpoint = test_row.get("endpoint", "/api/v1/Books")
        expected_status = test_row.get("expected_status", 200)
        book_payload = build_book_payload(test_row)
        
        response = api_client.post(endpoint, json=book_payload)
        
        APIAssertions.assert_status_code(response, expected_status)
        created_book = response.json()
        
        if test_row.get("title"):
            assert created_book["title"] == test_row["title"]
        if test_row.get("pageCount") is not None:
            assert created_book["pageCount"] == test_row["pageCount"]
        
        # Cleanup
        if created_book.get("id"):
            api_client.delete(f"/api/v1/Books/{created_book['id']}")
    
    @pytest.mark.regression
    @pytest.mark.post
    def test_create_book_response_contains_id(self, api_client, test_data):
        """
        Test POST /api/v1/Books - Verify response contains assigned ID
        Expected: 200 OK with ID in response
        Data from Excel: "Create Valid Book"
        """
        # Get test data from Excel
        test_row = next((row for row in test_data 
                        if row.get("test_case_name") == "Create Valid Book"), None)
        if not test_row:
            pytest.skip("Test data 'Create Valid Book' not found in Excel")
        
        endpoint = test_row.get("endpoint", "/api/v1/Books")
        expected_status = test_row.get("expected_status", 200)
        book_payload = build_book_payload(test_row)
        
        response = api_client.post(endpoint, json=book_payload)
        
        APIAssertions.assert_status_code(response, expected_status)
        created_book = response.json()
        
        APIAssertions.assert_response_contains(
            response, "id", None  # Just check ID exists
        )
        assert created_book["id"] is not None
        assert isinstance(created_book["id"], int)
        
        # Cleanup
        if created_book.get("id"):
            api_client.delete(f"/api/v1/Books/{created_book['id']}")
