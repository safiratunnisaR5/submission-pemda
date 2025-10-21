import unittest
import pandas as pd
from utils.transform import transform_data
import numpy as np
from unittest.mock import patch

class TestTransformData(unittest.TestCase):
    def test_transform_cleaning(self):
        data = {
            "title": ["Unknown Product", "Valid Product", "Invalid Rating", "Negative Price", None],
            "price": [100, 200, 300, -10, None],
            "rating": [4.5, 4.0, 6.5, 3.5, None],
            "colors": ["3", "2", "x", "1", None],
            "size": ["M", "L", "S", "XL", None],
            "gender": ["Men", "Women", "Unisex", "Men", None],
            "image_url": ["url1", "url2", "url3", "url4", None],
            "timestamp": ["2025-05-02T12:00:00"] * 5
        }

        df = pd.DataFrame(data)
        transformed = transform_data(df)

        # Only valid product should remain
        self.assertEqual(len(transformed), 1)
        self.assertEqual(transformed.iloc[0]["title"], "Valid Product")
        self.assertAlmostEqual(transformed.iloc[0]["price"], 200 * 16000)
        self.assertEqual(transformed.iloc[0]["rating"], 4.0)
        self.assertEqual(transformed.iloc[0]["colors"], 2)

    def test_transform_empty(self):
        with patch('logging.Logger.warning') as mock_warning:
            df = transform_data(pd.DataFrame())
            mock_warning.assert_called_once_with("Empty DataFrame received for transformation")
            self.assertTrue(df.empty)

    def test_transform_duplicates(self):
        data = {
            "title": ["Product A", "Product A"],
            "price": [100, 100],
            "rating": [4.5, 4.5]
        }
        df = pd.DataFrame(data)
        transformed = transform_data(df)
        self.assertEqual(len(transformed), 1)

    def test_transform_missing_columns(self):
        data = {
            "title": ["Product A"],
            "price": [100]
        }
        df = pd.DataFrame(data)
        transformed = transform_data(df)
        self.assertEqual(len(transformed), 1)
        self.assertEqual(transformed.iloc[0]["title"], "Product A")

    def test_transform_invalid_rating(self):
        data = {
            "title": ["Product A"],
            "price": [100],
            "rating": [10]
        }
        df = pd.DataFrame(data)
        transformed = transform_data(df)
        self.assertTrue(transformed.empty)

if __name__ == "__main__":
    unittest.main()