# transformer.py
import pandas as pd
import logging

logger = logging.getLogger("transformer")

class DataTransformer:
    def clean_and_transform(self, raw_data):
        logger.info(" Starting data cleaning and transformation...")
        if not raw_data:
            logger.warning(" No raw data to transform.")
            return pd.DataFrame()

        cleaned = []
        for item in raw_data:
            try:
                cleaned.append({
                    "date": item["date"],
                    "location": item["location"],
                    "total_cases": int(item["total_cases"]),
                    "new_cases": int(item["new_cases"]),
                    "total_deaths": int(item["total_deaths"]),
                    "new_deaths": int(item["new_deaths"])
                })
            except KeyError as e:
                logger.error(f" Missing field {e} in record: {item}")
            except (ValueError, TypeError) as e:
                logger.error(f" Invalid value in record {item}: {e}")

        df = pd.DataFrame(cleaned)
        logger.info(f" Cleaned and transformed {len(df)} records.")
        return df
    