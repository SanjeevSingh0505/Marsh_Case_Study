# noaa_data_preprocessing.py
# # Read NOAA files into a DataFrame
# 
# Install the project once from its root with `python -m pip install -e .`. The package locates the project root, so this notebook does not depend on its working directory. Cell 6 saves the filtered and cleaned dataframe as Parquet under `data/enriched/`.

# %%
from pathlib import Path

import pandas as pd

from noaa_storm_events import get_config_value, get_project_root, parse_damage_value

project_root = get_project_root()
config_path = project_root / "config" / "config.yaml"
raw_dir = project_root / get_config_value(config_path, "paths.noaa_data")
files = sorted(raw_dir.glob("*.csv.gz"))

print(f"Reading from: {raw_dir}")
print(f"Files found: {len(files)}")
for file in files:
    print(file.name)

if not files:
    raise FileNotFoundError(f"No .csv.gz files found in {raw_dir}")

df = pd.concat(
    [pd.read_csv(file, compression="gzip") for file in files],
    ignore_index=True,
)

print(f"\nDataFrame shape: {df.shape}")
display(df.head(2))

# %%
df.columns

# %%
#Applying business filter as per config.yaml file to filter the data for analysis

from noaa_storm_events.common_utils import read_yaml_config

peril_filters = read_yaml_config(config_path)["analysis"]["peril_filters"]
filtered_frames = []

for peril, filter_config in peril_filters.items():
    mask = (
        df["EVENT_TYPE"].isin(filter_config["event_types"])
        & df["STATE"].isin(filter_config["states"])
    )
    peril_df = df.loc[mask].copy()
    if peril_df.empty:
        raise ValueError(f"No NOAA rows matched the configured filter for {peril!r}")
    peril_df["PERIL"] = peril
    filtered_frames.append(peril_df)

df = pd.concat(filtered_frames, ignore_index=True)
print(f"Filtered DataFrame shape: {df.shape}")
display(df.head())
df["PERIL"].value_counts()

# %%
for column in ("DAMAGE_PROPERTY", "DAMAGE_CROPS"):
    df[column] = df[column].map(parse_damage_value)

df[["DAMAGE_PROPERTY", "DAMAGE_CROPS"]].head()

# %%
enriched_dir = project_root / get_config_value(config_path, "paths.enriched_data")
enriched_dir.mkdir(parents=True, exist_ok=True)
parquet_path = enriched_dir / "noaa_storm_events.parquet"

df.to_parquet(parquet_path, index=False, engine="pyarrow")
print(f"Saved {len(df):,} rows to {parquet_path}")


