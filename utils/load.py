import pandas as pd
import gspread
from google.oauth2 import service_account
import logging
import os
from typing import Optional

# Configure logging
logger = logging.getLogger(__name__)

def load_to_csv(df: pd.DataFrame, file_path: str) -> None:
    """
    Save DataFrame to CSV file
    
    Args:
        df: DataFrame to save
        file_path: Path to output CSV file
    """
    try:
        if df.empty:
            logger.warning("Empty DataFrame - nothing to save to CSV")
            return
            
        # Create directory if it doesn't exist
        os.makedirs(os.path.dirname(file_path) or ".", exist_ok=True)
        
        df.to_csv(file_path, index=False)
        logger.info(f"Successfully saved {len(df)} rows to {file_path}")
        
    except Exception as e:
        logger.error(f"Failed to save CSV: {str(e)}")
        raise

def load_to_gsheet(
    df: pd.DataFrame,
    spreadsheet_id: str,
    worksheet_name: str,
    creds_path: str
) -> None:
    """
    Load DataFrame to Google Sheets
    
    Args:
        df: DataFrame to upload
        spreadsheet_id: Google Sheets ID
        worksheet_name: Worksheet name
        creds_path: Path to service account credentials JSON
    """
    try:
        if df.empty:
            logger.warning("Empty DataFrame - nothing to upload to Google Sheets")
            return
            
        if not os.path.exists(creds_path):
            raise FileNotFoundError(f"Credentials file not found: {creds_path}")
            
        logger.info(f"Uploading {len(df)} rows to Google Sheets")
        
        # Authenticate
        scopes = ["https://www.googleapis.com/auth/spreadsheets"]
        credentials = service_account.Credentials.from_service_account_file(
            creds_path, scopes=scopes
        )
        client = gspread.authorize(credentials)
        
        # Open spreadsheet
        spreadsheet = client.open_by_key(spreadsheet_id)
        
        # Get or create worksheet
        try:
            worksheet = spreadsheet.worksheet(worksheet_name)
            logger.info(f"Using existing worksheet: {worksheet_name}")
        except gspread.exceptions.WorksheetNotFound:
            logger.info(f"Creating new worksheet: {worksheet_name}")
            worksheet = spreadsheet.add_worksheet(
                title=worksheet_name,
                rows=max(100, len(df) + 1),
                cols=len(df.columns)
            )
        
        # Clear existing data
        worksheet.clear()
        
        # Resize if needed
        if worksheet.col_count < len(df.columns):
            worksheet.resize(cols=len(df.columns))
        
        # Update with new data
        data = [df.columns.values.tolist()] + df.values.tolist()
        worksheet.update(data)
        
        logger.info(f"Successfully updated Google Sheet: {spreadsheet.title} > {worksheet.title}")
        
    except Exception as e:
        logger.error(f"Google Sheets upload failed: {str(e)}")
        raise