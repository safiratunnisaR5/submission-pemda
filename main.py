from utils.extract import extract_data
from utils.transform import transform_data
from utils.load import load_to_csv, load_to_gsheet
import os
import logging
from dotenv import load_dotenv
import sys

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('etl_pipeline.log'),
        logging.StreamHandler()
    ]
)

# Load environment variables
load_dotenv()

# Configuration
BASE_URL = "https://fashion-studio.dicoding.dev/"
GOOGLE_SHEET_ID = os.getenv("GOOGLE_SHEET_ID")
WORKSHEET_NAME = os.getenv("GOOGLE_SHEET_WORKSHEET")
CREDS_FILE = os.getenv("GOOGLE_SERVICE_ACCOUNT_FILE")
OUTPUT_CSV = "products.csv"

def validate_environment():
    """Validate required environment variables"""
    if not GOOGLE_SHEET_ID:
        logging.warning("Google Sheet ID not configured - skipping Google Sheets upload")
    if not CREDS_FILE or not os.path.exists(CREDS_FILE):
        logging.warning("Google Sheets credentials file not found - skipping Google Sheets upload")

def main():
    try:
        logging.info("Starting ETL pipeline")
        
        # Validate environment
        validate_environment()
        
        # Extract
        logging.info("Extracting data from source")
        raw_df = extract_data(BASE_URL, max_pages=50)  # Reduced pages for testing
        
        if raw_df.empty:
            logging.error("No data extracted - check the source website")
            sys.exit(1)
            
        logging.info(f"Extracted {len(raw_df)} raw records")
        
        # Transform
        logging.info("Transforming data")
        transformed_df = transform_data(raw_df)
        
        if transformed_df.empty:
            logging.error("No data after transformation")
            sys.exit(1)
            
        logging.info(f"Transformed to {len(transformed_df)} clean records")
        
        # Load to CSV
        try:
            load_to_csv(transformed_df, OUTPUT_CSV)
            logging.info(f"Successfully saved data to {OUTPUT_CSV}")
        except Exception as e:
            logging.error(f"Failed to save CSV: {str(e)}")
            sys.exit(1)
        
        # Load to Google Sheets if configured
        if GOOGLE_SHEET_ID and WORKSHEET_NAME and CREDS_FILE and os.path.exists(CREDS_FILE):
            try:
                load_to_gsheet(transformed_df, GOOGLE_SHEET_ID, WORKSHEET_NAME, CREDS_FILE)
                logging.info("Successfully uploaded data to Google Sheets")
            except Exception as e:
                logging.error(f"Google Sheets upload failed: {str(e)}")
        else:
            logging.warning("Skipping Google Sheets upload - configuration incomplete")
        
        logging.info("ETL pipeline completed successfully")
        
    except Exception as e:
        logging.error(f"ETL pipeline failed: {str(e)}", exc_info=True)
        sys.exit(1)

if __name__ == "__main__":
    main()