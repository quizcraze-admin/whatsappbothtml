"""
Excel/CSV Parser Utilities
Handles file parsing for number uploads
"""
import csv
import openpyxl
from io import StringIO

def parse_excel_file(file):
    """Parse Excel file and extract name/phone data"""
    try:
        workbook = openpyxl.load_workbook(file)
        sheet = workbook.active
        
        data_rows = []
        
        # Check if file has data rows (skip header)
        for row_index in range(2, sheet.max_row + 1):
            name = str(sheet.cell(row=row_index, column=1).value or '').strip()
            phone = str(sheet.cell(row=row_index, column=2).value or '').strip()
            if name or phone:  # If either name or phone has data, consider it a data row
                data_rows.append({'row': row_index, 'name': name, 'phone': phone})
        
        return data_rows
        
    except Exception as e:
        raise ValueError(f'Failed to read Excel file: {str(e)}')

def parse_csv_file(file):
    """Parse CSV file and extract name/phone data"""
    try:
        file.seek(0)  # Reset file pointer
        csv_content = file.read().decode('utf-8')
        csv_reader = csv.reader(StringIO(csv_content))
        
        data_rows = []
        
        # Skip header row
        next(csv_reader, None)
        
        # Process CSV rows
        for row_index, row in enumerate(csv_reader, start=2):
            if len(row) >= 2:
                name = str(row[0]).strip()
                phone = str(row[1]).strip()
                if name or phone:  # If either name or phone has data, consider it a data row
                    data_rows.append({'row': row_index, 'name': name, 'phone': phone})
        
        return data_rows
        
    except Exception as e:
        raise ValueError(f'Failed to read CSV file: {str(e)}')

def validate_file_format(filename):
    """Validate if file format is supported"""
    supported_extensions = ('.xlsx', '.xls', '.csv')
    if not filename.lower().endswith(supported_extensions):
        raise ValueError(f'Only Excel and CSV files {supported_extensions} are supported')
    return True

def get_file_extension(filename):
    """Get file extension from filename"""
    return filename.lower().split('.')[-1] if '.' in filename else ''

def parse_file_by_extension(file, filename):
    """Parse file based on its extension"""
    extension = get_file_extension(filename)
    
    if extension in ['xlsx', 'xls']:
        return parse_excel_file(file)
    elif extension == 'csv':
        return parse_csv_file(file)
    else:
        raise ValueError(f'Unsupported file format: {extension}') 