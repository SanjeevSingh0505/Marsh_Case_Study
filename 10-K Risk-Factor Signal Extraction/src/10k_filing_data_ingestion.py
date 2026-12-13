# %%
from common_utils import get_project_root, ingest_latest_10k, load_config

PROJECT_DIR = get_project_root()

# %%
import pandas as pd

config_path = PROJECT_DIR / "config" / "config.yaml"
config = load_config(config_path)
filing_count = config["filings"]["latest_10k_count"]
companies = config["filings"]["companies"]
if not companies:
    raise ValueError("No companies configured under filings.companies")

company_filings = []
for company in companies:
    ticker = company["ticker"]
    print(f"Downloading {filing_count} latest 10-K filings for {company['name']} ({ticker})")
    filings = ingest_latest_10k(
        ticker=ticker,
        config_path=config_path,
        project_dir=PROJECT_DIR,
        n=filing_count,
    )
    filings.insert(0, "company", company["name"])
    filings.insert(1, "ticker", ticker)
    filings.insert(2, "segment", company["segment"])
    company_filings.append(filings)

all_filings = pd.concat(company_filings, ignore_index=True)
display(all_filings)


