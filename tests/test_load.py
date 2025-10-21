import unittest
import pandas as pd
import os
from unittest.mock import patch, MagicMock, mock_open
import gspread
from utils.load import load_to_csv, load_to_gsheet

class TestLoadData(unittest.TestCase):
    def setUp(self):
        self.test_df = pd.DataFrame({
            "title": ["Test Product"],
            "price": [100.0],
            "rating": [4.0],
            "timestamp": ["2024-01-01T00:00:00"]
        })
        
    def test_load_to_csv_success(self):
        test_file = "test_output.csv"
        
        # Test successful save
        load_to_csv(self.test_df, test_file)
        self.assertTrue(os.path.exists(test_file))
        
        # Test file content
        saved_df = pd.read_csv(test_file)
        self.assertEqual(len(saved_df), 1)
        self.assertEqual(saved_df.iloc[0]['title'], "Test Product")
        
        # Clean up
        os.remove(test_file)

    def test_load_to_csv_empty(self):
        with patch('logging.Logger.warning') as mock_warning:
            load_to_csv(pd.DataFrame(), "empty.csv")
            mock_warning.assert_called_once_with("Empty DataFrame - nothing to save to CSV")

    def test_load_to_csv_error(self):
        with patch('pandas.DataFrame.to_csv', side_effect=Exception("Test error")):
            with self.assertRaises(Exception):
                load_to_csv(self.test_df, "error.csv")

    @patch("utils.load.gspread.authorize")
    @patch("utils.load.service_account.Credentials.from_service_account_file")
    @patch("utils.load.os.path.exists", return_value=True)
    def test_load_to_gsheet_success(self, mock_exists, mock_credentials, mock_authorize):
        # Setup mock objects
        mock_worksheet = MagicMock()
        mock_worksheet.row_count = 100
        mock_worksheet.col_count = 2

        mock_spreadsheet = MagicMock()
        mock_spreadsheet.worksheet.side_effect = gspread.exceptions.WorksheetNotFound()
        mock_spreadsheet.add_worksheet.return_value = mock_worksheet

        mock_client = MagicMock()
        mock_client.open_by_key.return_value = mock_spreadsheet
        mock_authorize.return_value = mock_client

        # Run the function
        load_to_gsheet(
            self.test_df, 
            "dummy_id", 
            "dummy_worksheet", 
            "dummy_creds.json"
        )

        # Verify calls
        mock_credentials.assert_called_once()
        mock_authorize.assert_called_once()
        mock_spreadsheet.add_worksheet.assert_called_once()
        mock_worksheet.clear.assert_called_once()
        mock_worksheet.update.assert_called_once()

    @patch("utils.load.os.path.exists", return_value=False)
    def test_load_to_gsheet_missing_creds(self, mock_exists):
        with self.assertRaises(FileNotFoundError):
            load_to_gsheet(
                self.test_df, 
                "dummy_id", 
                "dummy_worksheet", 
                "missing_creds.json"
            )

    def test_load_to_gsheet_empty(self):
        with patch('logging.Logger.warning') as mock_warning:
            load_to_gsheet(
                pd.DataFrame(), 
                "dummy_id", 
                "dummy_worksheet", 
                "dummy_creds.json"
            )
            mock_warning.assert_called_once_with("Empty DataFrame - nothing to upload to Google Sheets")

if __name__ == '__main__':
    unittest.main()