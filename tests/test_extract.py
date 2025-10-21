import unittest
from unittest.mock import patch, MagicMock
import pandas as pd
from utils.extract import extract_data, parse_product_card, parse_price, parse_rating, parse_detail, parse_colors

class TestExtractData(unittest.TestCase):
    @patch('utils.extract.requests.get')
    def test_extract_data_success(self, mock_get):
        # Mock HTML response
        mock_response = MagicMock()
        mock_response.content = """
        <html>
            <div class="collection-card">
                <div class="product-title">Test Product</div>
                <div class="price">$10.99</div>
                <img class="collection-image" src="test.jpg"/>
                <div>Rating: 4.5</div>
                <div>Gender: Men</div>
                <div>Size: M</div>
                <div>Colors: 2</div>
            </div>
        </html>
        """
        mock_get.return_value = mock_response
        
        df = extract_data("https://test.com", max_pages=1)
        self.assertFalse(df.empty)
        self.assertEqual(len(df), 1)
        self.assertEqual(df.iloc[0]['title'], "Test Product")

    @patch('utils.extract.requests.get')
    def test_extract_data_empty_page(self, mock_get):
        mock_response = MagicMock()
        mock_response.content = "<html></html>"
        mock_get.return_value = mock_response
        
        df = extract_data("https://test.com", max_pages=1)
        self.assertTrue(df.empty)

    def test_parse_product_card_valid(self):
        card = MagicMock()

        # Simulate .select_one() for title, price, image
        card.select_one.side_effect = [
            MagicMock(text="Test Product"),
            MagicMock(text="$10.99"),
            MagicMock(get=MagicMock(return_value="test.jpg"))
        ]

        # Simulate .find() for gender, size, colors
        card.find.side_effect = [
            "Gender: Men",
            "Size: M",
            "Colors: 2"
        ]

        product = parse_product_card(card)

        self.assertEqual(product['title'], "Test Product")
        self.assertEqual(product['price'], 10.99)
        self.assertEqual(product['image_url'], "test.jpg")
        self.assertEqual(product['gender'], "Men")
        self.assertEqual(product['size'], "M")
        self.assertEqual(product['colors'], 2)

    def test_parse_price_valid(self):
        self.assertEqual(parse_price("$10.99"), 10.99)
        self.assertEqual(parse_price("10.99"), 10.99)

    def test_parse_price_invalid(self):
        self.assertIsNone(parse_price("Price Unavailable"))
        self.assertIsNone(parse_price("invalid"))

    def test_parse_rating_valid(self):
        card = MagicMock()
        card.stripped_strings = ["Rating: 4.5", "Other text"]
        self.assertEqual(parse_rating(card), 4.5)

    def test_parse_rating_invalid(self):
        card = MagicMock()
        card.stripped_strings = ["No rating here"]
        self.assertIsNone(parse_rating(card))

    def test_parse_detail_valid(self):
        card = MagicMock()
        card.find.return_value = "Gender: Men"
        self.assertEqual(parse_detail(card, "Gender"), "Men")

    def test_parse_detail_invalid(self):
        card = MagicMock()
        card.find.return_value = None
        self.assertIsNone(parse_detail(card, "Gender"))

    def test_parse_colors_valid(self):
        card = MagicMock()
        card.find.return_value = "Colors: 2"
        self.assertEqual(parse_colors(card), 2)

    def test_parse_colors_invalid(self):
        card = MagicMock()
        card.find.return_value = None
        self.assertIsNone(parse_colors(card))


if __name__ == '__main__':
    unittest.main()
