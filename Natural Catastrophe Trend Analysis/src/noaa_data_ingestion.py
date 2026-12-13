# noaa_data_ingestion.py
# - **Objective:** Download NOAA storm-event detail files for the configured years.
# 
# - **Source file:** `StormEvents_details-ftp_v1.0_d<year>_c<date>.csv.gz` from NOAA.
# 
# - **Sink file:** `data/raw/noaa/` (original files are kept unchanged).
# - **Version:** 1.0
# - **Bug history:** v1.0 — Initial version; no bugs reported

# %%
from noaa_storm_events.common_utils import get_project_root

PROJECT_DIR = get_project_root()

# %%

# Load project configuration.
from noaa_storm_events.common_utils import read_yaml_config

CONFIG_PATH = PROJECT_DIR / "config" / "config.yaml"
CONFIG = read_yaml_config(CONFIG_PATH)

print(f"Loaded config: {CONFIG_PATH}")

# %%
# Find the latest available NOAA details file for each configured year.
import re
from urllib.request import urlopen

index_html = urlopen(
    CONFIG["source"]["noaa_storm_events_index"],
    timeout=CONFIG["download"]["index_timeout_seconds"],
).read().decode("utf-8", errors="replace")

files_by_year = {}
for year in range(CONFIG["analysis"]["start_year"], CONFIG["analysis"]["end_year"] + 1):
    pattern = rf"{re.escape(CONFIG['source']['details_file_prefix'])}_d{year}_c\d{{8}}\.csv\.gz"
    matches = sorted(set(re.findall(pattern, index_html)))
    if not matches:
        raise FileNotFoundError(f"NOAA has no details CSV listed for {year}")
    files_by_year[year] = matches[-1]

for year, filename in files_by_year.items():
    print(f"{year}: {filename}")

# %%
# Download the selected NOAA files into the configured raw-data folder.
from shutil import copyfileobj
from urllib.parse import urljoin
from urllib.request import urlopen

raw_dir = PROJECT_DIR / CONFIG["paths"]["noaa_data"]
raw_dir.mkdir(parents=True, exist_ok=True)
downloaded_files = {}

for year, filename in files_by_year.items():
    destination = raw_dir / filename
    if destination.exists() and destination.stat().st_size > 0:
        print(f"Already downloaded: {filename}")
        downloaded_files[year] = destination
        continue

    partial_file = destination.with_name(destination.name + ".part")
    partial_file.unlink(missing_ok=True)
    file_url = urljoin(CONFIG["source"]["noaa_storm_events_index"], filename)

    with urlopen(file_url, timeout=CONFIG["download"]["file_timeout_seconds"]) as response:
        with partial_file.open("wb") as output_file:
            copyfileobj(response, output_file)

    if partial_file.stat().st_size == 0:
        raise RuntimeError(f"Downloaded an empty file for {year}: {filename}")

    partial_file.replace(destination)
    print(f"Saved {filename} ({destination.stat().st_size / (1024 * 1024):.1f} MB)")
    downloaded_files[year] = destination

missing_files = [
    filename for filename in files_by_year.values()
    if not (raw_dir / filename).is_file()
]
if missing_files:
    raise RuntimeError(f"Some NOAA files are missing: {missing_files}")

print(f"\nVerified: {len(downloaded_files)} yearly NOAA files are in {raw_dir}")

# %%



