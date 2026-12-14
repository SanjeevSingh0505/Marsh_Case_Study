# SEC 10-K Risk-Factor Signal Extraction

This project analyzes Item 1A risk-factor language in 10-K filings for eight configured insurers over reporting years 2023-2025. It provides two approaches: regex-based keyword counts and Gemini-based semantic theme counts.

## Folder guide

| Path | Purpose |
| --- | --- |
| `config/config.yaml` | SEC source settings, company/ticker list, risk themes, and API configuration. |
| `data/raw/sec_filings/` | Downloaded SEC 10-K filing HTML. |
| `data/enriched/` | Extracted Item 1A text and filing metadata (`sec_item_1a_risk_factors.parquet`). |
| `data/curated/` | Keyword and semantic theme-count tables, including per-1,000-word rates. |
| `analysis_output/` | Interactive Plotly charts. |
| `genAi_prompts/` | Prompt template used for semantic theme extraction. |
| `notebook/` | Regex and GenAI analysis notebooks. |
| `src/` | SEC filing ingestion, Item 1A extraction, and shared utilities. |
| `10-K Risk-Factor Signal Extraction_Memo.html` / `_memo.pdf` | Executive summary of the findings. |
| `assumption.md` | Analysis scope and interpretation notes. |

## Run on a new system

Requirements: Python 3.10 or newer, internet access, and the VS Code Jupyter extension (or another Jupyter frontend). From this project directory, create an isolated environment and install the project:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e .
python -m pip install ipykernel
```

Set `sec.user_agent` in `config/config.yaml` to an appropriate contact string for SEC requests. To run the GenAI notebook, provide your own Google Gemini API key in the local `sec.API_key` setting. Keep credentials private; do not email or commit a populated secret value.

Open this project directory in VS Code, select `.venv` as the notebook kernel, and run the notebooks from top to bottom:

1. `notebook/10k_filing_exploratory_analysis_regEx.ipynb` produces the keyword-based results.
2. `notebook/10k_filing_exploratory_analysis_genAI.ipynb` uses the Gemini API and `genAi_prompts/risk_extraction_prompt.text` to produce semantic results. Its model calls may be subject to API quotas or charges.

Both notebooks run the shared SEC ingestion and Item 1A extraction scripts. Existing project data may be refreshed from SEC when the ingestion scripts run; data and chart exports are written under the folders described above.

## Outputs and interpretation

Open the chart HTML files in `analysis_output/` in a browser. The curated Parquet tables are in `data/curated/`; memo HTML and PDF files are in the project root.

Theme counts describe language in regulatory disclosures, not measured exposure, losses, or proof that an insurer's underlying risk changed. Read the assumptions before interpreting differences between companies or years.
