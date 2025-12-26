"""
Google Sheets Manager
=====================
Read from and write to Google Sheets using service account authentication.

Usage:
    python google_sheets_manager.py --action write --sheet-id ABC123 --data leads.json --sheet-name "Leads"
    python google_sheets_manager.py --action read --sheet-id ABC123 --sheet-name "Leads" --output data.json
    python google_sheets_manager.py --action append --sheet-id ABC123 --data new_leads.json

Actions:
    - write: Overwrite sheet with new data
    - read: Read sheet data to JSON
    - append: Add rows to existing sheet
    - clear: Clear sheet contents
"""

import argparse
import json
import os
import logging
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('.tmp/logs/google_sheets.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def get_sheets_service():
    """Initialize Google Sheets API service."""
    try:
        from google.oauth2 import service_account
        from googleapiclient.discovery import build
        
        creds_path = os.getenv('GOOGLE_APPLICATION_CREDENTIALS', 'credentials.json')
        
        if not os.path.exists(creds_path):
            raise FileNotFoundError(f"Credentials file not found: {creds_path}")
        
        credentials = service_account.Credentials.from_service_account_file(
            creds_path,
            scopes=['https://www.googleapis.com/auth/spreadsheets']
        )
        
        service = build('sheets', 'v4', credentials=credentials)
        return service.spreadsheets()
        
    except ImportError:
        logger.error("Google API libraries not installed. Run: pip install google-api-python-client google-auth")
        raise

def json_to_rows(data: list, include_header: bool = True) -> list:
    """Convert list of dicts to rows (list of lists) for Sheets."""
    if not data:
        return []
    
    # Get all unique keys
    keys = []
    for item in data:
        for key in item.keys():
            if key not in keys:
                keys.append(key)
    
    rows = []
    if include_header:
        rows.append(keys)
    
    for item in data:
        row = [str(item.get(key, '')) for key in keys]
        rows.append(row)
    
    return rows

def rows_to_json(rows: list) -> list:
    """Convert rows (list of lists) to list of dicts."""
    if not rows or len(rows) < 2:
        return []
    
    headers = rows[0]
    data = []
    
    for row in rows[1:]:
        item = {}
        for i, header in enumerate(headers):
            if i < len(row):
                item[header] = row[i]
            else:
                item[header] = ''
        data.append(item)
    
    return data

def write_to_sheet(service, spreadsheet_id: str, sheet_name: str, data: list):
    """Write data to a sheet (overwrites existing content)."""
    rows = json_to_rows(data)
    
    if not rows:
        logger.warning("No data to write")
        return
    
    # Clear existing content
    range_name = f"{sheet_name}!A:ZZ"
    service.values().clear(
        spreadsheetId=spreadsheet_id,
        range=range_name
    ).execute()
    
    # Write new data
    body = {'values': rows}
    result = service.values().update(
        spreadsheetId=spreadsheet_id,
        range=f"{sheet_name}!A1",
        valueInputOption='RAW',
        body=body
    ).execute()
    
    logger.info(f"Updated {result.get('updatedRows')} rows in {sheet_name}")
    return result

def append_to_sheet(service, spreadsheet_id: str, sheet_name: str, data: list):
    """Append data to existing sheet."""
    rows = json_to_rows(data, include_header=False)
    
    if not rows:
        logger.warning("No data to append")
        return
    
    body = {'values': rows}
    result = service.values().append(
        spreadsheetId=spreadsheet_id,
        range=f"{sheet_name}!A:A",
        valueInputOption='RAW',
        insertDataOption='INSERT_ROWS',
        body=body
    ).execute()
    
    logger.info(f"Appended {len(rows)} rows to {sheet_name}")
    return result

def read_from_sheet(service, spreadsheet_id: str, sheet_name: str) -> list:
    """Read data from a sheet."""
    range_name = f"{sheet_name}!A:ZZ"
    
    result = service.values().get(
        spreadsheetId=spreadsheet_id,
        range=range_name
    ).execute()
    
    rows = result.get('values', [])
    logger.info(f"Read {len(rows)} rows from {sheet_name}")
    
    return rows_to_json(rows)

def clear_sheet(service, spreadsheet_id: str, sheet_name: str):
    """Clear all content from a sheet."""
    range_name = f"{sheet_name}!A:ZZ"
    
    service.values().clear(
        spreadsheetId=spreadsheet_id,
        range=range_name
    ).execute()
    
    logger.info(f"Cleared {sheet_name}")

def batch_update(service, spreadsheet_id: str, sheet_name: str, data: list, batch_size: int = 1000):
    """Write large datasets in batches to avoid API limits."""
    rows = json_to_rows(data)
    
    if len(rows) <= batch_size:
        return write_to_sheet(service, spreadsheet_id, sheet_name, data)
    
    logger.info(f"Large dataset ({len(rows)} rows), using batch update")
    
    # Clear first
    clear_sheet(service, spreadsheet_id, sheet_name)
    
    # Write header
    header_body = {'values': [rows[0]]}
    service.values().update(
        spreadsheetId=spreadsheet_id,
        range=f"{sheet_name}!A1",
        valueInputOption='RAW',
        body=header_body
    ).execute()
    
    # Write data in batches
    data_rows = rows[1:]
    for i in range(0, len(data_rows), batch_size):
        batch = data_rows[i:i + batch_size]
        body = {'values': batch}
        
        start_row = i + 2  # +2 because of header and 1-indexing
        service.values().update(
            spreadsheetId=spreadsheet_id,
            range=f"{sheet_name}!A{start_row}",
            valueInputOption='RAW',
            body=body
        ).execute()
        
        logger.info(f"Written batch {i//batch_size + 1}: rows {start_row} to {start_row + len(batch) - 1}")
    
    logger.info(f"Batch update complete: {len(data_rows)} data rows written")

def main():
    parser = argparse.ArgumentParser(description='Manage Google Sheets data')
    parser.add_argument('--action', required=True, 
                        choices=['write', 'read', 'append', 'clear'],
                        help='Action to perform')
    parser.add_argument('--sheet-id', required=True, help='Google Spreadsheet ID')
    parser.add_argument('--sheet-name', default='Sheet1', help='Sheet/tab name')
    parser.add_argument('--data', help='Input JSON file (for write/append)')
    parser.add_argument('--output', help='Output JSON file (for read)')
    parser.add_argument('--batch-size', type=int, default=1000, help='Batch size for large writes')
    
    args = parser.parse_args()
    
    # Ensure log directory exists
    Path('.tmp/logs').mkdir(parents=True, exist_ok=True)
    
    try:
        service = get_sheets_service()
        
        if args.action == 'write':
            if not args.data:
                raise ValueError("--data required for write action")
            with open(args.data, 'r') as f:
                data = json.load(f)
            batch_update(service, args.sheet_id, args.sheet_name, data, args.batch_size)
            print(f"✓ Wrote {len(data)} records to {args.sheet_name}")
            
        elif args.action == 'append':
            if not args.data:
                raise ValueError("--data required for append action")
            with open(args.data, 'r') as f:
                data = json.load(f)
            append_to_sheet(service, args.sheet_id, args.sheet_name, data)
            print(f"✓ Appended {len(data)} records to {args.sheet_name}")
            
        elif args.action == 'read':
            data = read_from_sheet(service, args.sheet_id, args.sheet_name)
            if args.output:
                with open(args.output, 'w') as f:
                    json.dump(data, f, indent=2)
                print(f"✓ Read {len(data)} records to {args.output}")
            else:
                print(json.dumps(data, indent=2))
                
        elif args.action == 'clear':
            clear_sheet(service, args.sheet_id, args.sheet_name)
            print(f"✓ Cleared {args.sheet_name}")
            
    except Exception as e:
        logger.error(f"Operation failed: {str(e)}", exc_info=True)
        raise

if __name__ == '__main__':
    main()
