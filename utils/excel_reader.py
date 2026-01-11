"""
Excel Reader Module
Reads test data from Excel files for pytest parametrization
"""
import openpyxl
from typing import List, Dict, Any
import os


class ExcelReader:
    """Utility class to read data from Excel files"""
    
    @staticmethod
    def read_excel(file_path: str, sheet_name: str) -> List[Dict[str, Any]]:
        """
        Read data from Excel file and return as list of dictionaries
        
        Args:
            file_path: Path to Excel file
            sheet_name: Name of the sheet to read
            
        Returns:
            List of dictionaries where each dict represents a row
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Excel file not found: {file_path}")
        
        workbook = openpyxl.load_workbook(file_path, data_only=True)
        
        if sheet_name not in workbook.sheetnames:
            raise ValueError(f"Sheet '{sheet_name}' not found in {file_path}")
        
        sheet = workbook[sheet_name]
        
        # Get headers from first row
        headers = []
        for cell in sheet[1]:
            headers.append(cell.value if cell.value else "")
        
        # Read data rows
        data = []
        for row in sheet.iter_rows(min_row=2, values_only=False):
            row_data = {}
            for idx, cell in enumerate(row):
                if idx < len(headers):
                    row_data[headers[idx]] = cell.value
            # Only add row if it has at least one non-empty value
            if any(row_data.values()):
                data.append(row_data)
        
        workbook.close()
        return data
    
    @staticmethod
    def get_test_data_for_parametrize(file_path: str, sheet_name: str) -> List[tuple]:
        """
        Get test data formatted for pytest.mark.parametrize
        
        Args:
            file_path: Path to Excel file
            sheet_name: Name of the sheet to read
            
        Returns:
            List of tuples suitable for pytest parametrization
        """
        data = ExcelReader.read_excel(file_path, sheet_name)
        result = []
        
        for row in data:
            # Convert dict to tuple of values in order
            # This assumes the Excel columns are in the correct order
            result.append(tuple(row.values()))
        
        return result
    
    @staticmethod
    def get_test_data_as_dicts(file_path: str, sheet_name: str) -> List[Dict[str, Any]]:
        """
        Get test data as list of dictionaries (preserves column names)
        
        Args:
            file_path: Path to Excel file
            sheet_name: Name of the sheet to read
            
        Returns:
            List of dictionaries with column names as keys
        """
        return ExcelReader.read_excel(file_path, sheet_name)
