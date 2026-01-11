"""
Test Suite for GET /api/v1/Books endpoints
All test data is loaded from Excel file (api_testdata.xlsx)
"""
import pytest
from utils.assertions import APIAssertions
from conftest import get_test_data_by_method, get_test_data_by_type, get_endpoint_with_id


class TestGetBooks:
    """Test class for GET Books endpoints - All data from Excel"""
    
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.get
    def test_get_all_books(self, api_client, test_data):
        """
        Test GET /api/v1/Books - Get all books
        Expected: 200 OK with list of books
        Data from Excel: "Get All Books"
        """
        # Get test data from Excel
        test_row = next((row for row in test_data if row.get("test_case_name") == "Get All Books"), None)
        print(test_row)
        if not test_row:
            pytest.skip("Test data 'Get All Books' not found in Excel")
        
        endpoint = test_row.get("endpoint")
        expected_status = test_row.get("expected_status")
        
        response = api_client.get(endpoint)
        
        APIAssertions.assert_status_code(response, expected_status)
        APIAssertions.assert_response_time(response, max_time=5.0)
        APIAssertions.assert_list_response(response, min_items=0)
        
        books = response.json()
        # Verify structure of first book if list is not empty
        if books:
            APIAssertions.assert_book_structure(books[0])
    
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.get
    def test_get_book_by_valid_id(self, api_client, created_book_id, test_data):
        """
        Test GET /api/v1/Books/{id} - Get book by valid ID
        Expected: 200 OK with book details
        Uses created_book_id fixture
        """
        if not created_book_id:
            pytest.skip("Book creation failed, skipping test")
        
        # Get test data from Excel for reference
        test_row = next((row for row in test_data 
                        if row.get("test_case_name") == "Get Book by ID 1"), None)
        expected_status = test_row.get("expected_status", 200) if test_row else 200
        
        endpoint = f"/api/v1/Books/{created_book_id}"
        response = api_client.get(endpoint)
        
        APIAssertions.assert_status_code(response, expected_status)
        APIAssertions.assert_response_time(response, max_time=5.0)
        
        book_data = response.json()
        APIAssertions.assert_book_structure(book_data)
        assert book_data["id"] == created_book_id, \
            f"Expected book ID {created_book_id}, got {book_data['id']}"
    
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.get
    @pytest.mark.parametrize("test_case_name", ["Get Book by ID 1", "Get Book by ID 2", "Get Book by ID 3"])
    def test_get_book_by_existing_ids(self, api_client, test_data, test_case_name):
        """
        Test GET /api/v1/Books/{id} - Get books by existing IDs from Excel
        Expected: 200 OK
        Data from Excel parametrization
        """
        # Get test data from Excel
        test_row = next((row for row in test_data if row.get("test_case_name") == test_case_name), None)
        if not test_row:
            pytest.skip(f"Test data '{test_case_name}' not found in Excel")
        
        book_id = test_row.get("book_id")
        endpoint_template = test_row.get("endpoint", "/api/v1/Books/{id}")
        expected_status = test_row.get("expected_status", 200)
        
        if book_id is None:
            pytest.skip(f"Book ID not specified in Excel for {test_case_name}")
        
        endpoint = get_endpoint_with_id(endpoint_template, book_id)
        response = api_client.get(endpoint)
        
        APIAssertions.assert_status_code(response, expected_status)
        book_data = response.json()
        APIAssertions.assert_book_structure(book_data)
        assert book_data["id"] == book_id
    
    @pytest.mark.negative
    @pytest.mark.get
    def test_get_book_by_invalid_id(self, api_client, test_data):
        """
        Test GET /api/v1/Books/{id} - Get book by invalid ID
        Expected: 404 Not Found
        Data from Excel: "Get Book Invalid ID"
        """
        # Get test data from Excel
        test_row = next((row for row in test_data 
                        if row.get("test_case_name") == "Get Book Invalid ID"), None)
        if not test_row:
            pytest.skip("Test data 'Get Book Invalid ID' not found in Excel")
        
        invalid_id = test_row.get("invalid_id", 999999)
        endpoint_template = test_row.get("endpoint", "/api/v1/Books/{id}")
        expected_status = test_row.get("expected_status", 404)
        
        endpoint = get_endpoint_with_id(endpoint_template, invalid_id)
        response = api_client.get(endpoint)
        
        APIAssertions.assert_status_code(response, expected_status)
    
    @pytest.mark.negative
    @pytest.mark.get
    @pytest.mark.parametrize("test_case_name", ["Get Book Zero ID", "Get Book Negative ID"])
    def test_get_book_by_invalid_ids(self, api_client, test_data, test_case_name):
        """
        Test GET /api/v1/Books/{id} - Get book by zero or negative ID
        Expected: 404 or 400
        Data from Excel parametrization
        """
        # Get test data from Excel
        test_row = next((row for row in test_data if row.get("test_case_name") == test_case_name), None)
        if not test_row:
            pytest.skip(f"Test data '{test_case_name}' not found in Excel")
        
        invalid_id = test_row.get("invalid_id")
        endpoint_template = test_row.get("endpoint", "/api/v1/Books/{id}")
        expected_status = test_row.get("expected_status", 400)
        
        if invalid_id is None:
            pytest.skip(f"Invalid ID not specified in Excel for {test_case_name}")
        
        endpoint = get_endpoint_with_id(endpoint_template, invalid_id)
        response = api_client.get(endpoint)
        
        # API might return 404 or 400 for invalid IDs
        assert response.status_code in [400, 404], \
            f"Expected 400 or 404, got {response.status_code}"
    
    @pytest.mark.regression
    @pytest.mark.get
    def test_get_all_books_response_structure(self, api_client, test_data):
        """
        Test GET /api/v1/Books - Verify response structure
        Expected: List with proper book structure
        Data from Excel: "Get All Books"
        """
        # Get test data from Excel
        test_row = next((row for row in test_data if row.get("test_case_name") == "Get All Books"), None)
        if not test_row:
            pytest.skip("Test data 'Get All Books' not found in Excel")
        
        endpoint = test_row.get("endpoint", "/api/v1/Books")
        expected_status = test_row.get("expected_status", 200)
        
        response = api_client.get(endpoint)
        
        APIAssertions.assert_status_code(response, expected_status)
        books = response.json()
        
        # Verify it's a list
        assert isinstance(books, list), "Response should be a list"
        
        # If books exist, verify structure of each
        if books:
            for book in books[:5]:  # Check first 5 books
                APIAssertions.assert_book_structure(book)
                # Verify required fields are not None
                assert book.get("id") is not None
                assert book.get("title") is not None
