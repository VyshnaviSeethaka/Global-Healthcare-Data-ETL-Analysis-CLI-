# api_client.py
import json
import logging
import os

logger = logging.getLogger("api_client")

class APIClient:
    def __init__(self, filepath="public_data/indiacovid_data.json"):
        self.filepath = filepath
        logger.info(f"Intialized APIClient with file: {self.filepath}")

    def fetch_data(self, country_code, start_date, end_date):
        """
        Load and filter historical data from local JSON file.
        Returns list of full records with location.
        """
        try:
            # 1. Check if file exists
            if not os.path.exists(self.filepath):
                logger.error(f" JSON file not found: {self.filepath}")
                logger.error(f" Current working directory: {os.getcwd()}")
                logger.error(f" Files in 'public_data/': {os.listdir('public_data') if os.path.exists('public_data') else 'No such directory'}")
                return []

            # 2. Load JSON
            with open(self.filepath, "r", encoding="utf-8") as f:
                data = json.load(f)

            if not isinstance(data, dict):
                logger.error(f" Invalid JSON structure. Expected object at top level.")
                return []

            # 3. Get country data
            country = data.get(country_code)
            if not country:
                logger.error(f" Country code {country_code} not found in JSON. Available: {list(data.keys())}")
                return []

            raw_records = country.get("data")
            if not isinstance(raw_records, list):
                logger.error(" 'data' field is not a list of daily records.")
                return []

            location = country.get("location", country_code)
            logger.info(f" Found data for {location} ({country_code}): {len(raw_records)} records")

            # 4. Filter by date and enrich with location
            filtered = []
            for entry in raw_records:
                if "date" not in entry:
                    continue
                if start_date <= entry["date"] <= end_date:
                    filtered.append({
                        "date": entry["date"],
                        "location": location,
                        "total_cases": entry.get("total_cases", 0),
                        "new_cases": entry.get("new_cases", 0),
                        "total_deaths": entry.get("total_deaths", 0),
                        "new_deaths": entry.get("new_deaths", 0)
                    })

            logger.info(f" Fetched {len(filtered)} records for {location} from {start_date} to {end_date}")
            return filtered

        except json.JSONDecodeError as je:
            logger.error(f" Invalid JSON format: {je}")
        except Exception as e:
            logger.error(f" Unexpected error: {e}")

        return []
    
    