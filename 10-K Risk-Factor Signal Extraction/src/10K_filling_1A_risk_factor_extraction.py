# %%
from pathlib import Path

import pandas as pd
from bs4 import BeautifulSoup
from common_utils import extract_item_1a, get_project_root

PROJECT_DIR = get_project_root()
FILING_DIR = PROJECT_DIR / "data" / "raw" / "sec_filings"
ENRICHED_DIR = PROJECT_DIR / "data" / "enriched"
CURATION_DIR = PROJECT_DIR / "data" / "curated"
OUTPUT_PATH = ENRICHED_DIR / "sec_item_1a_risk_factors.parquet"
OUTPUT_CURATION_PATH = CURATION_DIR / "sec_item_1a_syntatic_theme_frequency.parquet"


files = sorted(FILING_DIR.glob("*.html"))
if not files:
    raise FileNotFoundError(f"No SEC filing HTML files found in {FILING_DIR}")

print(f"Found {len(files)} filing files.")

# %%
records = []
for file_path in files:
    html = file_path.read_text(encoding="utf-8", errors="replace")
    filing_text = BeautifulSoup(html, "html.parser").get_text(
        separator=" ",
        strip=True,
    )
    try:
        item_1a_text = extract_item_1a(filing_text)
    except ValueError as exc:
        raise ValueError(f"Failed to extract {file_path.name}: {exc}") from exc
    records.append({"file_name": file_path.name, "item_1a_text": item_1a_text})

df = pd.DataFrame.from_records(
    records,
    columns=["file_name", "item_1a_text"],
)
ENRICHED_DIR.mkdir(parents=True, exist_ok=True)
df.to_parquet(OUTPUT_PATH, index=False)

summary = df[["file_name"]].copy()
summary["text_characters"] = df["item_1a_text"].str.len()
print(f"Saved {len(df)} extracted sections to {OUTPUT_PATH}")
print(summary.to_string(index=False))

# %%
import re

import pandas as pd
import yaml
from common_utils import get_project_root

PROJECT_DIR = get_project_root()
CONFIG_PATH = PROJECT_DIR / "config" / "config.yaml"
OUTPUT_PATH = PROJECT_DIR / "data" / "enriched" / "sec_item_1a_risk_factors.parquet"

config = yaml.safe_load(CONFIG_PATH.read_text(encoding="utf-8"))
risk_themes = config.get("risk_themes")
if not isinstance(risk_themes, dict) or not risk_themes:
    raise ValueError("config.yaml must define at least one risk theme")

df = pd.read_parquet(OUTPUT_PATH)
required_columns = {"file_name", "item_1a_text"}
missing_columns = required_columns.difference(df.columns)
if missing_columns:
    raise ValueError(f"Parquet is missing required columns: {sorted(missing_columns)}")

invalid_text = ~df["item_1a_text"].map(lambda value: isinstance(value, str))
if invalid_text.any():
    bad_files = df.loc[invalid_text, "file_name"].tolist()
    raise TypeError(f"Non-text Item 1A values found for: {bad_files}")

filing_year = df["file_name"].str.extract(r"_10K_(\d{4})_", expand=False)
if filing_year.isna().any():
    bad_files = df.loc[filing_year.isna(), "file_name"].tolist()
    raise ValueError(f"Could not extract filing year from: {bad_files}")
df["year"] = filing_year.astype(int)

df["word_count"] = df["item_1a_text"].str.split().str.len()
if df["word_count"].isna().any() or (df["word_count"] <= 0).any():
    raise ValueError("Item 1A text must contain at least one word in every filing")
df["word_count"] = df["word_count"].astype(int)

theme_patterns = {}
for theme_column, theme_config in risk_themes.items():
    keywords = theme_config.get("keywords")
    if not isinstance(keywords, list) or not keywords:
        raise ValueError(f"Theme {theme_column!r} must have a non-empty keywords list")

    patterns = []
    for keyword in keywords:
        if not isinstance(keyword, str) or not keyword.strip():
            raise ValueError(f"Theme {theme_column!r} has an invalid keyword: {keyword!r}")
        phrase_pattern = r"\s+".join(re.escape(word) for word in keyword.split())
        patterns.append(re.compile(phrase_pattern, re.IGNORECASE))
    theme_patterns[theme_column] = patterns


def count_keyword_matches(text, patterns):
    return sum(
        1
        for pattern in patterns
        for _ in pattern.finditer(text)
    )


output_theme_columns = []
for theme_column, patterns in theme_patterns.items():
    df[theme_column] = df["item_1a_text"].map(
        lambda text: count_keyword_matches(text, patterns)
    )
    normalized_column = f"{theme_column}_per_1000_words"
    df[normalized_column] = df[theme_column] / df["word_count"] * 1000
    output_theme_columns.extend([theme_column, normalized_column])

output_columns = ["file_name", "year", "word_count", "item_1a_text", *output_theme_columns]
df = df[output_columns]
df.to_parquet(OUTPUT_PATH, index=False)
df.to_parquet(OUTPUT_CURATION_PATH, index=False)

print(f"Updated {OUTPUT_PATH} with year, word count, and {len(theme_patterns)} normalized theme columns.")
print(df[["file_name", "year", "word_count", *output_theme_columns]].to_string(index=False))


