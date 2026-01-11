"""
Test Suite for PUT /api/v1/Books/{id} endpoint
All test data is loaded from Excel file (api_testdata.xlsx)
"""
import pytest
from utils.assertions import APIAssertions
from conftest import get_test_data_by_method, get_test_data_by_type, build_book_payload, get_endpoint_with_id


class TestUpdateBook:
    """Test class for PUT Books endpoint - All data from Excel"""
    
    @pytest.mark.smoke
    @pytest.mark.positive
    @pytest.mark.put
    def test_update_existing_book(self, api_client, created_book_id, test_data):
        """
        Test PUT /api/v1/Books/{id} - Update existing book
        Expected: 200 OK with updated book data
        Data from Excel: "Update Existing Book"
        """
        if not created_book_id:
            pytest.skip("Book creation failed, skipping test")
        
        # Get test data from Excel
        test_row = next((row for row in test_data 
                        if row.get("test_case_name") == "Update Existing Book"), None)
        if not test_row:
            pytest.skip("Test data 'Update Existing Book' not found in Excel")
        
        endpoint_template = test_row.get("endpoint", "/api/v1/Books/{id}")
        expected_status = test_row.get("expected_status", 200)
        
        # Build updated payload from Excel data
        updated_data = build_book_payload(test_row)
        updated_data["id"] = created_book_id
        
        endpoint = get_endpoint_with_id(endpoint_template, created_book_id)
        response = api_client.put(endpoint, json=updated_data)
        
        APIAssertions.assert_status_code(response, expected_status)
        APIAssertions.assert_response_time(response, max_time=5.0)
        
        updated_book = response.json()
        APIAssertions.assert_book_structure(updated_book)
        
        # Verify updated values
        assert updated_book["id"] == created_book_id
        if test_row.get("title"):
            assert updated_book["title"] == test_row["title"]
        if test_row.get("description"):
            assert updated_book["description"] == test_row["description"]
        if test_row.get("pageCount") is not None:
            assert updated_book["pageCount"] == test_row["pageCount"]
    
    @pytest.mark.regression
    @pytest.mark.positive
    @pytest.mark.put
    def test_update_book_partial_fields(self, api_client, created_book_id, test_data):
        """
        Test PUT /api/v1/Books/{id} - Update book with partial fields
        Expected: 200 OK
        Data from Excel: "Update Book Partial"
        """
        if not created_book_id:
            pytest.skip("Book creation failed, skipping test")
        
        # Get test data from Excel
        test_row = next((row for row in test_data 
                        if row.get("test_case_name") == "Update Book Partial"), None)
        if not test_row:
            pytest.skip("Test data 'Update Book Partial' not found in Excel")
        
        # Get current book data first
        get_response = api_client.get(f"/api/v1/Books/{created_book_id}")
        current_book = get_response.json()
        
        # Update only title from Excel data
        updated_data = current_book.copy()
        if test_row.get("title"):
            updated_data["title"] = test_row["title"]
        
        endpoint_template = test_row.get("endpoint", "/api/v1/Books/{id}")
        endpoint = get_endpoint_with_id(endpoint_template, created_book_id)
        expected_status = test_row.get("expected_status", 200)
        
        response = api_client.put(endpoint, json=updated_data)
        
        APIAssertions.assert_status_code(response, expected_status)
        updated_book = response.json()
        
        if test_row.get("title"):
            assert updated_book["title"] == test_row["title"]
        assert updated_book["id"] == created_book_id
    
    @pytest.mark.negative
    @pytest.mark.put
    def test_update_nonexistent_book(self, api_client, test_data):
        """
        Test PUT /api/v1/Books/{id} - Update non-existing book
        Expected: 404 Not Found
        Data from Excel: "Update Non-existent Book"
        """
        # Get test data from Excel
        test_row = next((row for row in test_data 
                        if row.get("test_case_name") == "Update Non-existent Book"), None)
        if not test_row:
            pytest.skip("Test data 'Update Non-existent Book' not found in Excel")
        
        invalid_id = test_row.get("invalid_id", 999999)
        endpoint_template = test_row.get("endpoint", "/api/v1/Books/{id}")
        expected_status = test_row.get("expected_status", 404)
        
        updated_data = build_book_payload(test_row)
        updated_data["id"] = invalid_id
        
        endpoint = get_endpoint_with_id(endpoint_template, invalid_id)
        response = api_client.put(endpoint, json=updated_data)
        
        APIAssertions.assert_status_code(response, expected_status)
    
    @pytest.mark.negative
    @pytest.mark.put
    def test_update_book_with_empty_payload(self, api_client, created_book_id, test_data):
        """
        Test PUT /api/v1/Books/{id} - Update book with empty payload
        Expected: 400 Bad Request
        Data from Excel: "Update Book Empty Payload"
        """
        if not created_book_id:
            pytest.skip("Book creation failed, skipping test")
        
        # Get test data from Excel
        test_row = next((row for row in test_data 
                        if row.get("test_case_name") == "Update Book Empty Payload"), None)
        if not test_row:
            pytest.skip("Test data 'Update Book Empty Payload' not found in Excel")
        
        endpoint_template = test_row.get("endpoint", "/api/v1/Books/{id}")
        endpoint = get_endpoint_with_id(endpoint_template, created_book_id)
        expected_status = test_row.get("expected_status", 400)
        
        empty_payload = build_book_payload(test_row)  # Will be empty
        
        response = api_client.put(endpoint, json=empty_payload)
        
        # API should reject empty payload
        assert response.status_code in [400, 500], \
            f"Expected 400 or 500 for empty payload, got {response.status_code}"
    
    @pytest.mark.regression
    @pytest.mark.put
    @pytest.mark.parametrize("test_case_name", ["Update Book Title 1", "Update Book Title 2", "Update Book Title 3"])
    def test_update_book_multiple_times(self, api_client, created_book_id, test_data, test_case_name):
        """
        Test PUT /api/v1/Books/{id} - Update book multiple times with different data
        Expected: 200 OK each time
        Data from Excel parametrization
        """
        if not created_book_id:
            pytest.skip("Book creation failed, skipping test")
        
        # Get test data from Excel
        test_row = next((row for row in test_data if row.get("test_case_name") == test_case_name), None)
        if not test_row:
            pytest.skip(f"Test data '{test_case_name}' not found in Excel")
        
        # Get current book
        get_response = api_client.get(f"/api/v1/Books/{created_book_id}")
        current_book = get_response.json()
        
        # Update with new data from Excel
        updated_data = current_book.copy()
        if test_row.get("title"):
            updated_data["title"] = test_row["title"]
        if test_row.get("pageCount") is not None:
            updated_data["pageCount"] = test_row["pageCount"]
        
        endpoint_template = test_row.get("endpoint", "/api/v1/Books/{id}")
        endpoint = get_endpoint_with_id(endpoint_template, created_book_id)
        expected_status = test_row.get("expected_status", 200)
        
        response = api_client.put(endpoint, json=updated_data)
        
        APIAssertions.assert_status_code(response, expected_status)
        updated_book = response.json()
        
        if test_row.get("title"):
            assert updated_book["title"] == test_row["title"]
        if test_row.get("pageCount") is not None:
            assert updated_book["pageCount"] == test_row["pageCount"]
    
    @pytest.mark.regression
    @pytest.mark.put
    def test_update_book_idempotency(self, api_client, created_book_id, test_data):
        """
        Test PUT /api/v1/Books/{id} - Verify idempotency (same update twice)
        Expected: Same result both times
        Data from Excel: "Update Book Idempotent"
        """
        if not created_book_id:
            pytest.skip("Book creation failed, skipping test")
        
        # Get test data from Excel
        test_row = next((row for row in test_data 
                        if row.get("test_case_name") == "Update Book Idempotent"), None)
        if not test_row:
            pytest.skip("Test data 'Update Book Idempotent' not found in Excel")
        
        # Get current book
        get_response = api_client.get(f"/api/v1/Books/{created_book_id}")
        current_book = get_response.json()
        
        # Prepare update data from Excel
        updated_data = current_book.copy()
        if test_row.get("title"):
            updated_data["title"] = test_row["title"]
        
        endpoint_template = test_row.get("endpoint", "/api/v1/Books/{id}")
        endpoint = get_endpoint_with_id(endpoint_template, created_book_id)
        expected_status = test_row.get("expected_status", 200)
        
        # First update
        response1 = api_client.put(endpoint, json=updated_data)
        APIAssertions.assert_status_code(response1, expected_status)
        result1 = response1.json()
        
        # Second update with same data
        response2 = api_client.put(endpoint, json=updated_data)
        APIAssertions.assert_status_code(response2, expected_status)
        result2 = response2.json()
        
        # Results should be the same
        assert result1["title"] == result2["title"]
        assert result1["id"] == result2["id"]
