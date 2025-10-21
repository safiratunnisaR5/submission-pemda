import pandas as pd
import logging

logger = logging.getLogger(__name__)

def transform_data(df: pd.DataFrame) -> pd.DataFrame:
    try:
        if df.empty:
            logger.warning("Empty DataFrame received for transformation")
            return df

        logger.info("Starting data transformation")
        df = df.copy()

        # Drop completely empty rows
        initial = len(df)
        df.dropna(how='all', inplace=True)
        logger.info(f"Removed {initial - len(df)} empty rows")

        # Remove duplicates
        before_dedup = len(df)
        df.drop_duplicates(inplace=True)
        logger.info(f"Removed {before_dedup - len(df)} duplicates")

        # Clean title
        if 'title' in df.columns:
            df = df[df['title'].notna()]
            df = df[~df['title'].str.contains("Unknown Product", case=False)]
            df['title'] = df['title'].str.strip()

        logger.info(f"Remaining after title filter: {len(df)}")

        # Clean price
        if 'price' in df.columns:
            df = df[df['price'].notna()]
            df['price'] = df['price'] * 16000
            df = df[df['price'] > 0]

        logger.info(f"Remaining after price filter: {len(df)}")

        # Rating validation
        if 'rating' in df.columns:
            df = df[df['rating'].notna()]
            df = df[(df['rating'] >= 0) & (df['rating'] <= 5)]

        logger.info(f"Remaining after rating filter: {len(df)}")

        # Clean other string columns
        for col in ['gender', 'size']:
            if col in df.columns:
                df[col] = df[col].astype(str).str.strip()
                df.loc[df[col].isin(['None', 'nan']), col] = None

        # Clean colors
        if 'colors' in df.columns:
            df['colors'] = pd.to_numeric(df['colors'], errors='coerce')
            df = df[df['colors'].notna()]
            df['colors'] = df['colors'].astype(int)

        logger.info(f"Remaining after colors filter: {len(df)}")

        final_cols = [col for col in [
            'title', 'price', 'rating', 'colors', 
            'size', 'gender', 'image_url', 'timestamp'
        ] if col in df.columns]

        logger.info(f"Transformation complete - {len(df)} valid records")
        return df[final_cols]

    except Exception as e:
        logger.error(f"Transformation failed: {str(e)}")
        raise
