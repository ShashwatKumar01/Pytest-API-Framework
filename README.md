# Pytest API Testing Framework

A comprehensive, production-ready pytest framework for REST API testing using Python. This framework demonstrates best practices for API automation testing with pytest, including Excel-based test data management, custom fixtures, markers, parallel execution, and HTML reporting.

## 📋 Table of Contents

- [Overview](#overview)
- [Project Structure](#project-structure)
- [Features](#features)
- [Installation](#installation)
- [Running Tests](#running-tests)
- [Test Markers](#test-markers)
- [Excel Test Data](#excel-test-data)
- [Framework Components](#framework-components)
- [Examples](#examples)

## 🎯 Overview

This framework is designed to test the **FakeRestAPI** demo service:
- **Base URL**: `https://fakerestapi.azurewebsites.net`
- **API Endpoints**: Books CRUD operations (GET, POST, PUT, DELETE)

The framework is built for:
- ✅ Learning pytest concepts deeply
- ✅ Interview demonstrations
- ✅ Real-world API testing practice
- ✅ Production-style test automation

## 📁 Project Structure

```
PytestRequestAPIFramework/
├── tests/                          # Test files
│   ├── test_get_books.py           # GET endpoint tests
│   ├── test_create_book.py         # POST endpoint tests
│   ├── test_update_book.py         # PUT endpoint tests
│   └── test_delete_book.py         # DELETE endpoint tests
│
├── testdata/                       # Test data files
│   ├── api_testdata.xlsx          # Excel data for parametrization
│   └── manual_testcases.xlsx      # Manual test case documentation
│
├── utils/                          # Utility modules
│   ├── api_client.py              # Reusable API client
│   ├── excel_reader.py            # Excel file reader
│   └── assertions.py              # Custom assertion methods
│
├── reports/                        # Test execution reports
│   └── report.html                # HTML test report (generated)
│
├── conftest.py                     # Pytest fixtures and configuration
├── pytest.ini                      # Pytest configuration and markers
├── requirements.txt                # Python dependencies
├── create_excel_files.py          # Script to generate Excel files
└── README.md                       # This file
```

## ✨ Features

### Core Features

- ✅ **Excel-based Test Data**: Parametrize tests using Excel files
- ✅ **Custom Fixtures**: Session, module, and function-scoped fixtures
- ✅ **Custom Markers**: Organize tests by type (smoke, regression, negative)
- ✅ **Parallel Execution**: Run tests in parallel using pytest-xdist
- ✅ **HTML Reporting**: Generate beautiful HTML test reports
- ✅ **Reusable API Client**: Centralized HTTP request handling
- ✅ **Custom Assertions**: Reusable assertion methods
- ✅ **Positive & Negative Tests**: Comprehensive test coverage
- ✅ **Setup & Teardown**: Automatic test cleanup

### Pytest Concepts Demonstrated

- Fixtures with different scopes (session, module, function)
- `pytest.mark.parametrize` with Excel data
- Custom markers and marker-based test selection
- `pytest.ini` configuration
- `conftest.py` for shared fixtures
- Command-line execution options
- HTML report generation
- Parallel test execution

## 🚀 Installation

### Prerequisites

- Python 3.7 or higher
- pip (Python package manager)

### Step 1: Clone or Navigate to Project

```bash
cd PytestRequestAPIFramework
```

### Step 2: Create Virtual Environment (Recommended)

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Generate Excel Test Data Files

```bash
python create_excel_files.py
```

This will create:
- `testdata/api_testdata.xlsx` - Test data for parametrization
- `testdata/manual_testcases.xlsx` - Manual test case documentation

## 🏃 Running Tests

### Run All Tests

```bash
pytest
```

### Run Tests with Verbose Output

```bash
pytest -v
```

### Run Tests and Generate HTML Report

```bash
pytest --html=reports/report.html --self-contained-html
```

The HTML report will be generated in the `reports/` directory.

### Run Tests in Parallel

```bash
# Auto-detect number of CPUs
pytest -n auto

# Use specific number of workers
pytest -n 4
```

### Run Specific Test File

```bash
pytest tests/test_get_books.py
```

### Run Specific Test Class

```bash
pytest tests/test_get_books.py::TestGetBooks
```

### Run Specific Test Method

```bash
pytest tests/test_get_books.py::TestGetBooks::test_get_all_books
```

### Run Tests Matching Pattern

```bash
# Run all tests with "get" in the name
pytest -k "get"

# Run all tests with "create" in the name
pytest -k "create"
```

## 🏷️ Test Markers

The framework uses custom markers to categorize tests. Use markers to run specific test suites:

### Available Markers

- `@pytest.mark.smoke` - Critical functionality tests
- `@pytest.mark.regression` - Comprehensive regression tests
- `@pytest.mark.negative` - Negative test cases (error handling)
- `@pytest.mark.positive` - Positive test cases (happy path)
- `@pytest.mark.get` - GET request tests
- `@pytest.mark.post` - POST request tests
- `@pytest.mark.put` - PUT request tests
- `@pytest.mark.delete` - DELETE request tests

### Run Tests by Marker

```bash
# Run only smoke tests
pytest -m smoke

# Run only regression tests
pytest -m regression

# Run only negative tests
pytest -m negative

# Run only positive tests
pytest -m positive

# Run GET endpoint tests
pytest -m get

# Run POST endpoint tests
pytest -m post

# Run multiple markers (OR logic)
pytest -m "smoke or regression"

# Run tests matching all markers (AND logic)
pytest -m "smoke and positive"

# Exclude specific markers
pytest -m "not negative"
```

## 📊 Excel Test Data

### api_testdata.xlsx

This file contains test data for pytest parametrization. The `BooksData` sheet includes:

| Column | Description |
|--------|-------------|
| test_case_name | Name of the test case |
| method | HTTP method (GET, POST, PUT, DELETE) |
| endpoint | API endpoint path |
| title | Book title (for POST/PUT) |
| description | Book description (for POST/PUT) |
| pageCount | Number of pages (for POST/PUT) |
| expected_status | Expected HTTP status code |

### manual_testcases.xlsx

This file contains manual test case documentation (not used for automation):

| Column | Description |
|--------|-------------|
| TestCaseID | Unique test case identifier |
| TestScenario | Description of test scenario |
| Endpoint | API endpoint |
| Method | HTTP method |
| Steps | Test execution steps |
| ExpectedResult | Expected outcome |

## 🧩 Framework Components

### 1. API Client (`utils/api_client.py`)

Reusable HTTP client for making API requests:

```python
from utils.api_client import APIClient

client = APIClient(base_url="https://fakerestapi.azurewebsites.net")
response = client.get("/api/v1/Books")
```

### 2. Excel Reader (`utils/excel_reader.py`)

Utility to read test data from Excel files:

```python
from utils.excel_reader import ExcelReader

data = ExcelReader.read_excel("testdata/api_testdata.xlsx", "BooksData")
```

### 3. Custom Assertions (`utils/assertions.py`)

Reusable assertion methods:

```python
from utils.assertions import APIAssertions

APIAssertions.assert_status_code(response, 200)
APIAssertions.assert_response_time(response, max_time=5.0)
APIAssertions.assert_book_structure(book_data)
```

### 4. Fixtures (`conftest.py`)

Pre-configured fixtures available to all tests:

- `base_url` - Base API URL (session scope)
- `api_headers` - Default headers (session scope)
- `api_client` - API client instance (session scope)
- `test_data` - Excel test data (module scope)
- `sample_book_data` - Sample book payload (function scope)
- `created_book_id` - Creates book and cleans up (function scope)
- `invalid_book_id` - Invalid ID for negative testing
- `empty_payload` - Empty payload for negative testing

## 📝 Examples

### Example 1: Run Smoke Tests in Parallel with HTML Report

```bash
pytest -m smoke -n auto --html=reports/report.html --self-contained-html
```

### Example 2: Run All GET Tests with Verbose Output

```bash
pytest -m get -v
```

### Example 3: Run Specific Test File with HTML Report

```bash
pytest tests/test_create_book.py --html=reports/create_book_report.html --self-contained-html
```

### Example 4: Run Tests Excluding Negative Cases

```bash
pytest -m "not negative" -v
```

### Example 5: Run Tests and Show Print Statements

```bash
pytest -s
```

### Example 6: Run Tests with Maximum Failures

```bash
# Stop after 5 failures
pytest --maxfail=5
```

### Example 7: Run Tests with Coverage (if pytest-cov installed)

```bash
pytest --cov=utils --cov=tests
```

## 🧪 Test Coverage

### GET Endpoints
- ✅ Get all books (200)
- ✅ Get single book by ID (200)
- ✅ Get book with invalid ID (404)
- ✅ Get book with negative/zero ID (400/404)

### POST Endpoints
- ✅ Create book with valid payload (200)
- ✅ Create book with missing required fields (400)
- ✅ Create book with invalid data types (400)
- ✅ Create book with negative page count (400)

### PUT Endpoints
- ✅ Update existing book (200)
- ✅ Update non-existing book (404)
- ✅ Update with invalid data (400)
- ✅ Update with empty payload (400)

### DELETE Endpoints
- ✅ Delete existing book (200)
- ✅ Delete already deleted book (404)
- ✅ Delete non-existing book (404)
- ✅ Delete with invalid ID (400/404)

## 🔧 Configuration

### pytest.ini

The `pytest.ini` file contains:
- Test discovery patterns
- Custom markers definition
- Output options
- Logging configuration

### Modifying Configuration

Edit `pytest.ini` to customize:
- Test discovery patterns
- Default command-line options
- Marker definitions
- Logging levels

## 📈 Reports

### HTML Report Location

Reports are generated in the `reports/` directory:
- Default: `reports/report.html`
- Custom: Specify path with `--html=path/to/report.html`

### Viewing Reports

Open the HTML file in any web browser to view:
- Test execution summary
- Pass/fail status
- Execution time
- Error details
- Test output

## 🐛 Troubleshooting

### Issue: Excel file not found

**Solution**: Run `python create_excel_files.py` to generate Excel files.

### Issue: Module not found errors

**Solution**: Ensure you're in the project root directory and virtual environment is activated.

### Issue: Tests failing due to network

**Solution**: Check internet connection and API availability at `https://fakerestapi.azurewebsites.net`.

### Issue: Import errors

**Solution**: Install all dependencies: `pip install -r requirements.txt`

## 📚 Learning Resources

This framework demonstrates:

1. **Fixtures**: Session, module, and function scopes
2. **Parametrization**: Using Excel data and `@pytest.mark.parametrize`
3. **Markers**: Custom markers for test organization
4. **Configuration**: `pytest.ini` and `conftest.py`
5. **Parallel Execution**: Using pytest-xdist
6. **Reporting**: HTML report generation
7. **Best Practices**: Clean code, reusable components, proper structure

## 🤝 Contributing

This is a learning/demonstration framework. Feel free to:
- Add more test cases
- Enhance utilities
- Improve documentation
- Add new features

## 📄 License

This project is for educational and demonstration purposes.

## 👨‍💻 Author

Created for learning pytest API testing framework concepts.

---

**Happy Testing! 🚀**
