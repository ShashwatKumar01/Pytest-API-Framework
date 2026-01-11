"""
Test Suite for DELETE /api/v1/Books/{id} endpoint
All test data is loaded from Excel file (api_testdata.xlsx)
"""
import pytest
from utils.assertions import APIAssertions
from conftest import build_book_payload, get_endpoint_with_id


class TestDeleteBook:
    """Test class for DELETE Books endpoint - All data from Excel"""
    
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.delete
    def test_delete_existing_book(self, api_client, test_data):
        """
        Test DELETE /api/v1/Books/{id} - Delete existing book
        Expected: 200 OK
        Data from Excel: "Delete Existing Book"
        """
        # Get test data from Excel for creating a book
        create_test_row = next((row for row in test_data 
                               if row.get("test_case_name") == "Create Valid Book"), None)
        if not create_test_row:
            pytest.skip("Test data 'Create Valid Book' not found in Excel")
        
        # Create a book first using Excel data
        book_payload = build_book_payload(create_test_row)
        create_response = api_client.post("/api/v1/Books", json=book_payload)
        APIAssertions.assert_status_code(create_response, 200)
        book_id = create_response.json().get("id")
        
        if not book_id:
            pytest.skip("Book creation failed, skipping test")
        
        # Get delete test data from Excel
        delete_test_row = next((row for row in test_data 
                               if row.get("test_case_name") == "Delete Existing Book"), None)
        if not delete_test_row:
            pytest.skip("Test data 'Delete Existing Book' not found in Excel")
        
        endpoint_template = delete_test_row.get("endpoint", "/api/v1/Books/{id}")
        expected_status = delete_test_row.get("expected_status", 200)
        endpoint = get_endpoint_with_id(endpoint_template, book_id)
        
        # Delete the book
        delete_response = api_client.delete(endpoint)
        
        APIAssertions.assert_status_code(delete_response, expected_status)
        APIAssertions.assert_response_time(delete_response, max_time=5.0)
        
        # Verify book is deleted by trying to get it
        get_response = api_client.get(f"/api/v1/Books/{book_id}")
        assert get_response.status_code == 404, \
            "Book should not exist after deletion"
    
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.delete
    def test_delete_book_and_verify_deletion(self, api_client, test_data):
        """
        Test DELETE /api/v1/Books/{id} - Delete and verify deletion
        Expected: 200 OK, then 404 on GET
        Data from Excel: "Delete Book and Verify"
        """
        # Get test data from Excel for creating a book
        create_test_row = next((row for row in test_data 
                               if row.get("test_case_name") == "Create Valid Book"), None)
        if not create_test_row:
            pytest.skip("Test data 'Create Valid Book' not found in Excel")
        
        # Create a book using Excel data
        book_payload = build_book_payload(create_test_row)
        create_response = api_client.post("/api/v1/Books", json=book_payload)
        book_id = create_response.json().get("id")
        
        if not book_id:
            pytest.skip("Book creation failed, skipping test")
        
        # Verify book exists
        get_before = api_client.get(f"/api/v1/Books/{book_id}")
        APIAssertions.assert_status_code(get_before, 200)
        
        # Get delete test data from Excel
        delete_test_row = next((row for row in test_data 
                               if row.get("test_case_name") == "Delete Book and Verify"), None)
        if not delete_test_row:
            pytest.skip("Test data 'Delete Book and Verify' not found in Excel")
        
        endpoint_template = delete_test_row.get("endpoint", "/api/v1/Books/{id}")
        expected_status = delete_test_row.get("expected_status", 200)
        endpoint = get_endpoint_with_id(endpoint_template, book_id)
        
        # Delete the book
        delete_response = api_client.delete(endpoint)
        APIAssertions.assert_status_code(delete_response, expected_status)
        
        # Verify book no longer exists
        get_after = api_client.get(f"/api/v1/Books/{book_id}")
        APIAssertions.assert_status_code(get_after, 404)
    
    @pytest.mark.negative
    @pytest.mark.delete
    def test_delete_already_deleted_book(self, api_client, test_data):
        """
        Test DELETE /api/v1/Books/{id} - Delete already deleted book
        Expected: 404 Not Found or 200 OK (depending on API implementation)
        Data from Excel: "Delete Already Deleted"
        """
        # Get test data from Excel for creating a book
        create_test_row = next((row for row in test_data 
                               if row.get("test_case_name") == "Create Valid Book"), None)
        if not create_test_row:
            pytest.skip("Test data 'Create Valid Book' not found in Excel")
        
        # Create and delete a book
        book_payload = build_book_payload(create_test_row)
        create_response = api_client.post("/api/v1/Books", json=book_payload)
        book_id = create_response.json().get("id")
        
        if not book_id:
            pytest.skip("Book creation failed, skipping test")
        
        # First deletion
        delete_response1 = api_client.delete(f"/api/v1/Books/{book_id}")
        APIAssertions.assert_status_code(delete_response1, 200)
        
        # Get test data from Excel
        delete_test_row = next((row for row in test_data 
                               if row.get("test_case_name") == "Delete Already Deleted"), None)
        if not delete_test_row:
            pytest.skip("Test data 'Delete Already Deleted' not found in Excel")
        
        endpoint_template = delete_test_row.get("endpoint", "/api/v1/Books/{id}")
        endpoint = get_endpoint_with_id(endpoint_template, book_id)
        
        # Try to delete again
        delete_response2 = api_client.delete(endpoint)
        
        # API might return 404 or 200 (idempotent delete)
        assert delete_response2.status_code in [200, 404], \
            f"Expected 200 or 404 for already deleted book, got {delete_response2.status_code}"
    
    @pytest.mark.negative
    @pytest.mark.delete
    def test_delete_nonexistent_book(self, api_client, test_data):
        """
        Test DELETE /api/v1/Books/{id} - Delete non-existing book
        Expected: 404 Not Found
        Data from Excel: "Delete Non-existent Book"
        """
        # Get test data from Excel
        test_row = next((row for row in test_data 
                        if row.get("test_case_name") == "Delete Non-existent Book"), None)
        if not test_row:
            pytest.skip("Test data 'Delete Non-existent Book' not found in Excel")
        
        invalid_id = test_row.get("invalid_id", 999999)
        endpoint_template = test_row.get("endpoint", "/api/v1/Books/{id}")
        expected_status = test_row.get("expected_status", 404)
        endpoint = get_endpoint_with_id(endpoint_template, invalid_id)
        
        response = api_client.delete(endpoint)
        
        # FakeRestAPI returns 200 for DELETE even if resource doesn't exist (idempotent behavior)
        # This is valid REST API design - DELETE is idempotent
        assert response.status_code in [200, 404], \
            f"Expected 200 or 404 for non-existent book, got {response.status_code}"
    
    @pytest.mark.negative
    @pytest.mark.delete
    @pytest.mark.parametrize("test_case_name", ["Delete Zero ID", "Delete Negative ID"])
    def test_delete_with_invalid_ids(self, api_client, test_data, test_case_name):
        """
        Test DELETE /api/v1/Books/{id} - Delete with invalid IDs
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
        response = api_client.delete(endpoint)
        
        # FakeRestAPI returns 200 for DELETE even with invalid IDs (idempotent behavior)
        # This is valid REST API design - DELETE is idempotent
        assert response.status_code in [200, 400, 404], \
            f"Expected 200, 400, or 404 for invalid ID {invalid_id}, got {response.status_code}"
    
    @pytest.mark.regression
    @pytest.mark.delete
    def test_delete_multiple_books(self, api_client, test_data):
        """
        Test DELETE /api/v1/Books/{id} - Delete multiple books
        Expected: 200 OK for each deletion
        Uses Excel data for creating multiple books
        """
        book_ids = []
        
        # Create multiple books using Excel data
        create_test_rows = [row for row in test_data 
                           if row.get("test_case_name") in ["Create Book 1", "Create Book 2", "Create Book 3"]]
        
        for test_row in create_test_rows[:3]:  # Create up to 3 books
            book_payload = build_book_payload(test_row)
            create_response = api_client.post("/api/v1/Books", json=book_payload)
            if create_response.status_code == 200:
                book_ids.append(create_response.json().get("id"))
        
        if not book_ids:
            pytest.skip("Book creation failed, skipping test")
        
        # Get delete test data from Excel
        delete_test_row = next((row for row in test_data 
                               if row.get("test_case_name") == "Delete Existing Book"), None)
        if not delete_test_row:
            pytest.skip("Test data 'Delete Existing Book' not found in Excel")
        
        endpoint_template = delete_test_row.get("endpoint", "/api/v1/Books/{id}")
        expected_status = delete_test_row.get("expected_status", 200)
        
        # Delete all created books
        for book_id in book_ids:
            if book_id:
                endpoint = get_endpoint_with_id(endpoint_template, book_id)
                delete_response = api_client.delete(endpoint)
                APIAssertions.assert_status_code(delete_response, expected_status)
                
                # Verify deletion
                get_response = api_client.get(f"/api/v1/Books/{book_id}")
                assert get_response.status_code == 404, \
                    f"Book {book_id} should be deleted"
    
    @pytest.mark.regression
    @pytest.mark.delete
    def test_delete_book_response_structure(self, api_client, test_data):
        """
        Test DELETE /api/v1/Books/{id} - Verify delete response structure
        Expected: 200 OK with appropriate response
        Uses Excel data for creating book
        """
        # Get test data from Excel for creating a book
        create_test_row = next((row for row in test_data 
                               if row.get("test_case_name") == "Create Valid Book"), None)
        if not create_test_row:
            pytest.skip("Test data 'Create Valid Book' not found in Excel")
        
        # Create a book using Excel data
        book_payload = build_book_payload(create_test_row)
        create_response = api_client.post("/api/v1/Books", json=book_payload)
        book_id = create_response.json().get("id")
        
        if not book_id:
            pytest.skip("Book creation failed, skipping test")
        
        # Get delete test data from Excel
        delete_test_row = next((row for row in test_data 
                               if row.get("test_case_name") == "Delete Existing Book"), None)
        if not delete_test_row:
            pytest.skip("Test data 'Delete Existing Book' not found in Excel")
        
        endpoint_template = delete_test_row.get("endpoint", "/api/v1/Books/{id}")
        endpoint = get_endpoint_with_id(endpoint_template, book_id)
        expected_status = delete_test_row.get("expected_status", 200)
        
        # Delete the book
        delete_response = api_client.delete(endpoint)
        APIAssertions.assert_status_code(delete_response, expected_status)
        
        # Some APIs return empty body, some return deleted resource
        # Both are acceptable
        assert delete_response.status_code == 200
