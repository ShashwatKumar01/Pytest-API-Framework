# Code Understanding Guide

This document explains the architecture and flow of the pytest API testing framework to help with debugging and extension.

## 📋 Table of Contents

1. [Architecture Overview](#architecture-overview)
2. [Data Flow](#data-flow)
3. [Key Components](#key-components)
4. [Common Patterns](#common-patterns)
5. [How Tests Work](#how-tests-work)
6. [Debugging Guide](#debugging-guide)
7. [Extension Points](#extension-points)

---

## 🏗️ Architecture Overview

### Framework Structure

```
Framework Flow:
Excel File (api_testdata.xlsx)
    ↓
ExcelReader (reads data)
    ↓
conftest.py (loads into test_data fixture)
    ↓
Test Files (use test_data fixture)
    ↓
Helper Functions (build payloads, filter data)
    ↓
APIClient (makes HTTP requests)
    ↓
APIAssertions (validates responses)
```

### Component Relationships

```
┌─────────────────┐
│   Excel File    │ (Source of Truth)
│ api_testdata.xlsx│
└────────┬────────┘
         │
         ↓
┌─────────────────┐
│  ExcelReader    │ (Reads Excel → Dict)
│  utils/excel_   │
│  reader.py      │
└────────┬────────┘
         │
         ↓
┌─────────────────┐
│   conftest.py   │ (Fixtures & Helpers)
│  - test_data    │
│  - api_client   │
│  - helpers      │
└────────┬────────┘
         │
         ↓
┌─────────────────┐
│   Test Files    │ (Test Logic)
│ tests/test_*.py  │
└────────┬────────┘
         │
         ↓
┌─────────────────┐
│  APIClient      │ (HTTP Requests)
│ utils/api_      │
│ client.py       │
└────────┬────────┘
         │
         ↓
┌─────────────────┐
│ APIAssertions   │ (Validations)
│ utils/assertions│
│ .py             │
└─────────────────┘
```

---

## 🔄 Data Flow

### 1. Excel to Test Execution Flow

```
Step 1: Excel File Created
├── create_excel_files.py generates api_testdata.xlsx
└── Contains 29 test data rows with 13 columns

Step 2: Test Execution Starts
├── pytest discovers tests in tests/ directory
└── conftest.py is automatically loaded

Step 3: Fixtures Initialize (Session Scope)
├── base_url() → "https://fakerestapi.azurewebsites.net"
├── api_headers() → {"Content-Type": "application/json", ...}
├── api_client() → APIClient instance (reused across all tests)
└── excel_test_data_path() → Path to Excel file

Step 4: Module Scope Fixture (per test file)
├── test_data() → Loads Excel data using ExcelReader
└── Returns: List[Dict] with all test rows

Step 5: Test Function Executes
├── Test receives test_data fixture
├── Finds specific row by test_case_name
├── Uses helper functions to build payload/endpoint
├── Makes API call via api_client
└── Validates response via APIAssertions
```

### 2. Excel Data Structure

**Excel Columns:**
- `test_case_name` - Unique identifier (used to find test data)
- `method` - HTTP method (GET, POST, PUT, DELETE)
- `endpoint` - API endpoint (may contain `{id}` placeholder)
- `book_id` - Book ID for operations
- `title`, `description`, `pageCount` - Book data fields
- `test_type` - "positive" or "negative"
- `expected_status` - Expected HTTP status code
- `invalid_id` - Invalid ID for negative tests

**Example Excel Row:**
```python
{
    'test_case_name': 'Create Valid Book',
    'method': 'POST',
    'endpoint': '/api/v1/Books',
    'book_id': 0,
    'title': 'Test Book Title',
    'description': 'Test Book Description',
    'pageCount': 100,
    'test_type': 'positive',
    'expected_status': 200
}
```

---

## 🧩 Key Components

### 1. ExcelReader (`utils/excel_reader.py`)

**Purpose:** Read Excel files and convert to Python dictionaries

**Key Methods:**
- `read_excel(file_path, sheet_name)` → List[Dict]
  - Reads Excel file
  - First row = headers (column names)
  - Subsequent rows = data
  - Returns list of dictionaries

- `get_test_data_as_dicts(file_path, sheet_name)` → List[Dict]
  - Wrapper around read_excel()
  - Returns same format

**Usage:**
```python
data = ExcelReader.get_test_data_as_dicts("testdata/api_testdata.xlsx", "BooksData")
# Returns: [{'test_case_name': '...', 'method': 'GET', ...}, ...]
```

### 2. APIClient (`utils/api_client.py`)

**Purpose:** Make HTTP requests to the API

**Key Methods:**
- `get(endpoint, params=None)` → requests.Response
- `post(endpoint, json=None)` → requests.Response
- `put(endpoint, json=None)` → requests.Response
- `delete(endpoint)` → requests.Response

**Features:**
- Session-based (reuses connection)
- Automatic base URL prepending
- Headers applied automatically

**Usage:**
```python
response = api_client.get("/api/v1/Books")
response = api_client.post("/api/v1/Books", json={"title": "Book"})
```

### 3. APIAssertions (`utils/assertions.py`)

**Purpose:** Reusable assertion methods for API responses

**Key Methods:**
- `assert_status_code(response, expected_status)` - Check HTTP status
- `assert_response_time(response, max_time=5.0)` - Check response time
- `assert_json_response(response)` - Validate JSON format
- `assert_book_structure(book_data)` - Validate book object structure
- `assert_list_response(response, min_items=0)` - Validate list response

**Usage:**
```python
APIAssertions.assert_status_code(response, 200)
APIAssertions.assert_book_structure(book_data)
```

### 4. conftest.py - Fixtures & Helpers

#### Fixtures (Available to all tests):

**Session Scope:**
- `base_url` → Base API URL string
- `api_headers` → Default headers dict
- `api_client` → APIClient instance (shared across all tests)
- `excel_test_data_path` → Path to Excel file

**Module Scope:**
- `test_data` → List of all Excel rows as dictionaries (loaded once per test file)

**Function Scope:**
- `sample_book_data` → Sample book payload (fallback, not from Excel)
- `created_book_id` → Creates book, yields ID, cleans up after test
- `test_setup_teardown` → Runs before/after each test (autouse=True)

**Utility Fixtures:**
- `invalid_book_id` → Returns 999999
- `empty_payload` → Returns {}
- `invalid_payload` → Returns invalid structure

#### Helper Functions:

**`get_test_data_by_method(test_data, method)`**
- Filters Excel rows by HTTP method
- Returns: List of matching rows

**`get_test_data_by_type(test_data, test_type)`**
- Filters by "positive" or "negative"
- Returns: List of matching rows

**`get_test_data_by_name(test_data, test_case_name)`**
- Finds specific test case by name
- Returns: Single dict or None

**`build_book_payload(row)`**
- Converts Excel row to API payload
- Handles type conversion (int for pageCount, book_id)
- Strips whitespace from strings
- Returns: Dict ready for JSON request

**`get_endpoint_with_id(endpoint_template, book_id)`**
- Replaces `{id}` placeholder in endpoint
- Example: "/api/v1/Books/{id}" + 123 → "/api/v1/Books/123"
- Returns: Endpoint string with ID

---

## 📝 Common Patterns

### Pattern 1: Finding Test Data from Excel

```python
# Find specific test case by name
test_row = next((row for row in test_data 
                if row.get("test_case_name") == "Create Valid Book"), None)

if not test_row:
    pytest.skip("Test data not found in Excel")
```

**Why this pattern?**
- `next()` with generator expression is efficient
- Returns first match or None
- Handles missing data gracefully with skip

### Pattern 2: Building API Payload

```python
# Get Excel row
test_row = next(...)

# Build payload using helper
book_payload = build_book_payload(test_row)
# Returns: {"id": 0, "title": "...", "pageCount": 100, ...}

# Use in API call
response = api_client.post(test_row["endpoint"], json=book_payload)
```

**Why this pattern?**
- Separates data (Excel) from structure (payload)
- Handles type conversion automatically
- Reusable across all tests

### Pattern 3: Endpoint with Dynamic ID

```python
# Excel has: endpoint = "/api/v1/Books/{id}"
# Need to replace {id} with actual ID

endpoint_template = test_row.get("endpoint")
book_id = test_row.get("book_id") or created_book_id
endpoint = get_endpoint_with_id(endpoint_template, book_id)
# Result: "/api/v1/Books/123"
```

**Why this pattern?**
- Excel stores template, code replaces placeholder
- Works for GET, PUT, DELETE operations
- Flexible for different ID sources

### Pattern 4: Parametrization with Excel Data

```python
@pytest.mark.parametrize("test_case_name", [
    "Create Book 1", 
    "Create Book 2", 
    "Create Book 3"
])
def test_create_multiple_books(self, api_client, test_data, test_case_name):
    # Find row for this parameter
    test_row = next((row for row in test_data 
                    if row.get("test_case_name") == test_case_name), None)
    # Use test_row...
```

**Why this pattern?**
- Runs same test with different Excel data
- Easy to add more test cases in Excel
- No code changes needed

### Pattern 5: Cleanup After Test

```python
# Create book
response = api_client.post("/api/v1/Books", json=book_payload)
created_book = response.json()
book_id = created_book.get("id")

# ... test logic ...

# Cleanup
if book_id:
    api_client.delete(f"/api/v1/Books/{book_id}")
```

**Why this pattern?**
- Prevents test data pollution
- Each test cleans up after itself
- Important for POST/PUT tests

---

## 🧪 How Tests Work

### Test Execution Flow

```
1. pytest discovers test files
   └─> Finds test_*.py files in tests/ directory

2. conftest.py loads (automatically)
   └─> Session fixtures initialize (base_url, api_client, etc.)

3. Test file loads
   └─> Module fixture test_data() loads Excel file
   └─> Returns list of all Excel rows

4. Test function executes
   ├─> Receives fixtures: api_client, test_data
   ├─> Finds specific Excel row by test_case_name
   ├─> Builds payload/endpoint using helpers
   ├─> Makes API call
   └─> Validates response

5. Cleanup (if needed)
   └─> Deletes created resources
```

### Example: Complete Test Flow

```python
def test_create_book_with_valid_data(self, api_client, test_data):
    # Step 1: Get test data from Excel
    test_row = next((row for row in test_data 
                    if row.get("test_case_name") == "Create Valid Book"), None)
    
    # Step 2: Extract values
    endpoint = test_row.get("endpoint", "/api/v1/Books")
    expected_status = test_row.get("expected_status", 200)
    
    # Step 3: Build payload
    book_payload = build_book_payload(test_row)
    # Result: {"id": 0, "title": "Test Book Title", ...}
    
    # Step 4: Make API call
    response = api_client.post(endpoint, json=book_payload)
    
    # Step 5: Validate
    APIAssertions.assert_status_code(response, expected_status)
    created_book = response.json()
    APIAssertions.assert_book_structure(created_book)
    
    # Step 6: Cleanup
    if created_book.get("id"):
        api_client.delete(f"/api/v1/Books/{created_book['id']}")
```

---

## 🐛 Debugging Guide

### Common Issues & Solutions

#### Issue 1: "Test data not found in Excel"

**Symptoms:**
```
pytest.skip("Test data 'Create Valid Book' not found in Excel")
```

**Causes:**
- Test case name doesn't match Excel
- Excel file not generated
- Wrong sheet name

**Solutions:**
1. Check Excel file exists: `testdata/api_testdata.xlsx`
2. Verify test_case_name matches exactly (case-sensitive)
3. Regenerate Excel: `python create_excel_files.py`
4. Check sheet name is "BooksData"

**Debug Code:**
```python
# Add to test to see what's available
print([row.get("test_case_name") for row in test_data])
```

#### Issue 2: "TypeError: int() argument must be a string"

**Symptoms:**
```
TypeError: int() argument must be a string, a bytes-like object or a number
```

**Causes:**
- Excel cell has non-numeric value for pageCount/book_id
- Empty cell being converted to int

**Solutions:**
1. Check Excel: pageCount and book_id columns should be numbers
2. `build_book_payload()` handles this, but verify Excel data
3. Use None or empty string in Excel for optional fields

**Debug Code:**
```python
# Check what Excel returns
test_row = next(...)
print(f"pageCount type: {type(test_row.get('pageCount'))}")
print(f"pageCount value: {test_row.get('pageCount')}")
```

#### Issue 3: "Endpoint not found" or 404 errors

**Symptoms:**
```
Expected status code 200, but got 404
```

**Causes:**
- Wrong endpoint in Excel
- {id} placeholder not replaced
- Book ID doesn't exist

**Solutions:**
1. Verify endpoint in Excel: `/api/v1/Books` or `/api/v1/Books/{id}`
2. Check `get_endpoint_with_id()` replaced {id}
3. For GET/PUT/DELETE, verify book_id exists in Excel

**Debug Code:**
```python
# Print endpoint before request
endpoint = get_endpoint_with_id(endpoint_template, book_id)
print(f"Calling endpoint: {endpoint}")
response = api_client.get(endpoint)
print(f"Response: {response.status_code} - {response.text}")
```

#### Issue 4: "Excel file not found"

**Symptoms:**
```
FileNotFoundError: Excel file not found: testdata/api_testdata.xlsx
```

**Causes:**
- Excel file not generated
- Wrong path
- Working directory issue

**Solutions:**
1. Run: `python create_excel_files.py`
2. Verify file exists: `ls testdata/api_testdata.xlsx`
3. Check path in conftest.py is correct

#### Issue 5: "Assertion failed: Book data missing required keys"

**Symptoms:**
```
AssertionError: Book data missing required keys: ['title']
```

**Causes:**
- API response doesn't match expected structure
- API returned error but test didn't check status first
- Response is not JSON

**Solutions:**
1. Check response status code first
2. Print response: `print(response.text)`
3. Verify API is working: Test manually with Postman/curl

**Debug Code:**
```python
response = api_client.post(endpoint, json=payload)
print(f"Status: {response.status_code}")
print(f"Response: {response.text}")
print(f"JSON: {response.json()}")
```

### Debugging Checklist

When a test fails:

1. ✅ Check Excel file exists and has correct data
2. ✅ Verify test_case_name matches Excel exactly
3. ✅ Print test_row to see what data was loaded
4. ✅ Print endpoint before API call
5. ✅ Print response status and body
6. ✅ Check if cleanup is interfering
7. ✅ Verify API is accessible (network/URL)
8. ✅ Check fixture dependencies (api_client, test_data)

### Useful Debug Snippets

```python
# Print all available test case names
print("Available test cases:")
for row in test_data:
    print(f"  - {row.get('test_case_name')}")

# Print specific row
test_row = next(...)
print(f"Test row: {test_row}")

# Print payload before sending
book_payload = build_book_payload(test_row)
print(f"Payload: {book_payload}")

# Print full response
print(f"Status: {response.status_code}")
print(f"Headers: {response.headers}")
print(f"Body: {response.text}")
print(f"JSON: {response.json()}")
```

---

## 🔧 Extension Points

### Adding a New Test Case

1. **Add to Excel:**
   - Open `testdata/api_testdata.xlsx`
   - Add new row with all required columns
   - Set test_case_name (unique)

2. **Add Test Method:**
   ```python
   def test_new_scenario(self, api_client, test_data):
       test_row = next((row for row in test_data 
                       if row.get("test_case_name") == "New Test Case"), None)
       # ... test logic
   ```

### Adding a New Helper Function

1. **Add to conftest.py:**
   ```python
   def new_helper_function(test_data, param):
       # Your logic
       return result
   ```

2. **Import in test file:**
   ```python
   from conftest import new_helper_function
   ```

### Adding a New Assertion

1. **Add to utils/assertions.py:**
   ```python
   @staticmethod
   def assert_new_condition(response, expected_value):
       # Your assertion logic
       assert condition, f"Error message"
   ```

2. **Use in tests:**
   ```python
   APIAssertions.assert_new_condition(response, expected_value)
   ```

### Adding a New Endpoint

1. **Update Excel:**
   - Add rows with new endpoint
   - Set method, endpoint, expected_status

2. **Create test file:**
   - `tests/test_new_endpoint.py`
   - Follow same pattern as existing tests

### Modifying Excel Structure

1. **Update create_excel_files.py:**
   - Add new column to headers
   - Add data to test_data rows

2. **Update helper functions:**
   - Modify `build_book_payload()` if needed
   - Update any filters that use new column

3. **Regenerate Excel:**
   - Run: `python create_excel_files.py`

---

## 📚 Key Concepts

### Fixture Scopes

- **Session:** Created once, shared across all tests
  - Use for: API client, base URL (expensive setup)
  
- **Module:** Created once per test file
  - Use for: Excel data loading (read once per file)
  
- **Function:** Created fresh for each test
  - Use for: Test-specific data, cleanup

### Excel Data Lookup

- Always use `test_case_name` to find data
- Use `next()` with generator for efficiency
- Always check if row exists (None check)
- Use `pytest.skip()` if data missing

### Payload Building

- Use `build_book_payload()` for consistency
- Handles type conversion automatically
- Only includes non-empty fields
- Strips whitespace from strings

### Endpoint Handling

- Store templates in Excel: `/api/v1/Books/{id}`
- Use `get_endpoint_with_id()` to replace {id}
- Works with book_id from Excel or created_book_id fixture

---

## 💡 Tips & Best Practices

1. **Always cleanup:** Delete created resources after tests
2. **Use fixtures:** Don't create API client manually
3. **Check Excel first:** Most issues are data-related
4. **Print for debugging:** Add print statements to see data flow
5. **Use parametrization:** For multiple similar test cases
6. **Follow naming:** test_case_name must match exactly
7. **Handle None:** Excel cells can be None, check before use
8. **Type conversion:** build_book_payload() handles this automatically

---

This guide should help you understand the codebase and debug issues effectively!
