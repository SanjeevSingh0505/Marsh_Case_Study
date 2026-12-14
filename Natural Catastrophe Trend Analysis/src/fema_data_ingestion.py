# # Fetch FEMA disaster declarations
# 
# Downloads all records from FEMA's DisasterDeclarationsSummaries API to data/raw/fema/DisasterDeclarationsSummaries.csv.

# %%
import json
import time
from http.client import IncompleteRead
from urllib.parse import urlencode
from urllib.request import urlopen

import pandas as pd

from noaa_storm_events.common_utils import get_project_root, read_yaml_config

PROJECT_DIR = get_project_root()
CONFIG = read_yaml_config(PROJECT_DIR / "config" / "config.yaml")
API_URL = CONFIG["source"]["fema_disaster_declarations"]
PAGE_SIZE = CONFIG["download"]["fema_page_size"]
OUTPUT_DIR = PROJECT_DIR / CONFIG["paths"]["fema_data"]
OUTPUT_FILE = OUTPUT_DIR / "DisasterDeclarationsSummaries.csv"
RETRY_ATTEMPTS = 3
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# %%
records = []
skip = 0
total_count = None

while total_count is None or skip < total_count:
    query = urlencode({"$top": PAGE_SIZE, "$skip": skip, "$inlinecount": "allpages"})
    for attempt in range(1, RETRY_ATTEMPTS + 1):
        try:
            with urlopen(
                f"{API_URL}?{query}",
                timeout=CONFIG["download"]["file_timeout_seconds"],
            ) as response:
                payload = json.load(response)
            break
        except IncompleteRead as error:
            if attempt == RETRY_ATTEMPTS:
                raise RuntimeError(
                    f"FEMA API returned an incomplete response at offset {skip} "
                    f"after {RETRY_ATTEMPTS} attempts"
                ) from error

            delay_seconds = 2 ** (attempt - 1)
            print(
                f"Incomplete FEMA response at offset {skip}; "
                f"retrying in {delay_seconds}s ({attempt}/{RETRY_ATTEMPTS})"
            )
            time.sleep(delay_seconds)

    if total_count is None:
        total_count = payload["metadata"]["count"]
    page = payload["DisasterDeclarationsSummaries"]
    if not page and skip < total_count:
        raise RuntimeError(f"FEMA API returned no records at offset {skip} of {total_count}")
    records.extend(page)
    skip += len(page)
    print(f"Fetched {skip:,} of {total_count:,} FEMA records")

if len(records) != total_count:
    raise RuntimeError(f"Expected {total_count} FEMA records, received {len(records)}")

pd.DataFrame.from_records(records).to_csv(OUTPUT_FILE, index=False)
saved_rows = len(pd.read_csv(OUTPUT_FILE))
if saved_rows != total_count:
    raise RuntimeError(f"CSV verification failed: expected {total_count} rows, found {saved_rows}")

print(f"Saved and verified {saved_rows:,} records to {OUTPUT_FILE}")

# %%
pd.read_csv(OUTPUT_FILE, nrows=1)


