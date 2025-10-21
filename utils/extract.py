import requests
from bs4 import BeautifulSoup
import logging
import pandas as pd
from datetime import datetime
from typing import Optional
import time
import re

logger = logging.getLogger(__name__)

def extract_data(base_url: str, max_pages: int = 5) -> pd.DataFrame:
    all_products = []
    headers = {
        'User-Agent': 'Mozilla/5.0'
    }
    
    base_url = base_url.rstrip('/') + '/'

    for page in range(1, max_pages + 1):
        url = base_url if page == 1 else f"{base_url}page{page}"
        logger.info(f"Fetching page {page}/{max_pages}: {url}")
        
        try:
            time.sleep(1)
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()

            soup = BeautifulSoup(response.content, 'html.parser')
            product_cards = soup.select('.collection-card')
            
            if not product_cards:
                logger.warning(f"No products found on page {page}")
                break
                
            for card in product_cards:
                try:
                    product = parse_product_card(card)
                    if product:
                        all_products.append(product)
                except Exception as e:
                    logger.warning(f"Failed to parse product: {e}")
                    
        except requests.exceptions.RequestException as e:
            logger.error(f"Request failed on page {page}: {e}")
            continue

    if not all_products:
        logger.error("No products extracted.")
        return pd.DataFrame()
    
    return pd.DataFrame(all_products)

def parse_product_card(card) -> Optional[dict]:
    try:
        title_elem = card.select_one('.product-title')
        price_elem = card.select_one('.price')
        image_elem = card.select_one('img.collection-image')

        if not all([title_elem, price_elem, image_elem]):
            return None
        
        title = title_elem.text.strip()
        price = parse_price(price_elem.text.strip())
        image_url = image_elem.get('src', '')
        rating = parse_rating(card)
        gender = parse_detail(card, "Gender")
        size = parse_detail(card, "Size")
        colors = parse_colors(card)

        return {
            'title': title,
            'price': price,
            'rating': rating,
            'gender': gender,
            'size': size,
            'colors': colors,
            'image_url': image_url,
            'timestamp': datetime.now().isoformat()
        }

    except Exception as e:
        logger.warning(f"parse_product_card failed: {e}")
        return None

def parse_price(price_text: str) -> Optional[float]:
    try:
        if "unavailable" in price_text.lower():
            return None
        return float(re.sub(r'[^\d.]', '', price_text))
    except Exception:
        logger.debug(f"Invalid price: {price_text}")
        return None

def parse_rating(card) -> Optional[float]:
    try:
        text_elements = list(card.stripped_strings)
        for text in text_elements:
            if "Rating" in text or "⭐" in text:
                match = re.search(r'(\d+(\.\d+)?)', text)
                if match:
                    return float(match.group(1))
        return None
    except Exception as e:
        logger.warning(f"Rating parsing failed: {str(e).encode('ascii', errors='ignore').decode()}")
        return None

def parse_detail(card, label: str) -> Optional[str]:
    try:
        if hasattr(card, 'find'):
            detail = card.find(string=lambda text: text and label in text)
            if detail:
                if isinstance(detail, str):
                    return detail.split(':')[1].strip()
                return str(detail).split(':')[1].strip()
        return None
    except Exception:
        return None

def parse_colors(card) -> Optional[int]:
    try:
        if hasattr(card, 'find'):
            colors_text = card.find(string=lambda text: text and "Color" in text)
        else:
            colors_text = str(card)
            
        if colors_text:
            match = re.search(r'(\d+)', str(colors_text))
            if match:
                return int(match.group(1))
        return None
    except Exception as e:
        logger.warning(f"Colors parsing failed: {e}")
        return None