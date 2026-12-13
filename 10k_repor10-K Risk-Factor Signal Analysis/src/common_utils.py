from pathlib import Path
import re
from urllib.parse import quote
import time

import pandas as pd
import requests
import yaml



def get_project_root() -> Path:
    """Return the SEC 10-K project root."""
    return Path(__file__).resolve().parents[1]


def extract_item_1a(text: str) -> str:
    """Extract Item 1A Risk Factors up to Item 1B or Item 2."""
    start_pattern = re.compile(
        r"\bitem\s+1a\s*\.\s*risk\s+factors\b",
        re.IGNORECASE,
    )
    end_pattern = re.compile(
        r"\bitem\s+(?:1b\s*[.:–—-]?\s*unresolved\s+staff\s+comments|"
        r"2\s*[.:–—-]?\s*properties)\b",
        re.IGNORECASE,
    )

    candidates = []
    for start in start_pattern.finditer(text):
        end = end_pattern.search(text, start.end())
        if end is not None:
            candidates.append((start, end))

    if not candidates:
        raise ValueError(
            "Could not find Item 1A Risk Factors followed by Item 1B or Item 2."
        )

    start, end = max(
        candidates,
        key=lambda pair: pair[1].start() - pair[0].end(),
    )
    section = text[start.end():end.start()].strip()
    if not section:
        raise ValueError("The Item 1A section is empty.")
    return section


def load_config(path):
    with Path(path).open(encoding="utf-8") as file:
        return yaml.safe_load(file)


def make_session(config):
    contact = config["sec"]["user_agent"]
    if "your-email@example.com" in contact or "@" not in contact:
        raise ValueError("Set sec.user_agent to your name and real contact email in config.yaml")
    session = requests.Session()
    session.headers.update({"User-Agent": contact, "Accept-Encoding": "gzip, deflate"})
    return session


def get_company_cik(ticker, config, session):
    response = session.get(config["sec"]["ticker_url"], timeout=30)
    response.raise_for_status()
    companies = response.json().values()
    match = next((item for item in companies if item["ticker"].upper() == ticker.upper()), None)
    if match is None:
        raise ValueError(f"Ticker not found: {ticker}")
    return str(match["cik_str"]).zfill(10)


def get_company_filings(cik, config, session):
    url = config["sec"]["submissions_url"].format(cik=str(cik).zfill(10))
    response = session.get(url, timeout=30)
    response.raise_for_status()
    return response.json()


def get_latest_10k(filings_data, n=3):
    recent = pd.DataFrame(filings_data["filings"]["recent"])
    result = (recent.loc[recent["form"].eq("10-K")]
              .sort_values("filingDate", ascending=False)
              .head(n).copy())
    if len(result) < n:
        raise ValueError(f"Only {len(result)} 10-K filings in recent history; check filings.files for older entries")
    return result[["accessionNumber", "filingDate", "reportDate", "primaryDocument"]].reset_index(drop=True)


def build_filing_url(cik, accession_number, primary_document, config):
    cik_number = str(int(cik))
    accession = accession_number.replace("-", "")
    document = quote(primary_document, safe="")
    return config["sec"]["archives_url"].format(cik=cik_number, accession=accession, document=document)


def download_10k(url, output_path, session, overwrite=False):
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists() and path.stat().st_size > 0 and not overwrite:
        return path
    response = session.get(url, timeout=60)
    response.raise_for_status()
    content = response.content
    if not content or b"<html" not in content[:5000].lower() and b"<!doctype html" not in content[:5000].lower():
        raise ValueError(f"Downloaded content does not appear to be HTML: {url}")
    path.write_bytes(content)
    return path


def ingest_latest_10k(ticker, config_path, project_dir, n=3):
    """Download the latest n annual filings and return their metadata."""
    config = load_config(config_path)
    output_dir = Path(project_dir) / config["paths"]["raw_filings"]
    with make_session(config) as session:
        cik = get_company_cik(ticker, config, session)
        time.sleep(0.2)
        metadata = get_company_filings(cik, config, session)
        filings = get_latest_10k(metadata, n=n)
        saved = []
        urls = []
        for _, row in filings.iterrows():
            url = build_filing_url(cik, row["accessionNumber"], row["primaryDocument"], config)
            year = row["reportDate"][:4]
            path = output_dir / f"{ticker.upper()}_10K_{year}_{row['accessionNumber']}.html"
            saved.append(str(download_10k(url, path, session)))
            urls.append(url)
            time.sleep(1)
    filings["download_url"] = urls
    filings["local_path"] = saved
    return filings
