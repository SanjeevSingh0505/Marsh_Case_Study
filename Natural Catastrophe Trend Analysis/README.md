# NOAA and FEMA Storm Risk Case Study

This project analyzes NOAA storm-event frequency and reported property/crop damage for configured perils and states over 2013-2023. FEMA disaster declarations are downloaded as a separate dataset; they are not joined to the NOAA analysis.

## Folder guide

| Path | Purpose |
| --- | --- |
| `config/config.yaml` | Source locations, years, event/peril/state filters, data paths, and download settings. |
| `data/raw/noaa/` | Original annual NOAA Storm Events detail files (`.csv.gz`). |
| `data/raw/fema/` | FEMA `DisasterDeclarationsSummaries.csv` downloaded from the public API. |
| `data/enriched/` | Filtered and cleaned NOAA events (`noaa_storm_events.parquet` and CSV). |
| `data/curated/` | Analysis-ready metric tables in Parquet format. |
| `analysis_output/` | Interactive Plotly charts and the local Plotly JavaScript runtime. |
| `notebook/` | `noaa_exploratory_analysis.ipynb`, which runs ingestion, preprocessing, analysis, and exports. |
| `src/` | Reusable NOAA/FEMA ingestion, preprocessing, and helper code. |
| `Natural Catastrophe Trend Analysis_Memo.html` and `Natural Catastrophe Trend Analysis_memo.pdf` | Executive summary of the findings. |
| `assumption.md` | Data-source and damage-parsing assumptions. |

## Run on a new system

Requirements: Python 3.10 or newer, internet access, and the VS Code Jupyter extension (or another Jupyter frontend). From this project directory, create an isolated environment and install the project:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e .
python -m pip install ipykernel
```

Open this project directory in VS Code, select `.venv` as the notebook kernel, and run `notebook/noaa_exploratory_analysis.ipynb` from top to bottom. Its setup cell runs the NOAA download, FEMA download, and NOAA preprocessing scripts before loading `data/enriched/noaa_storm_events.parquet`.

The notebook needs network access to NOAA's Storm Events index and the FEMA Disaster Declarations API. No LLM or API key is required. FEMA data is fetched independently and is not used in the NOAA trend calculations.

## Outputs and interpretation

The notebook writes metric tables to `data/curated/` and interactive charts to `analysis_output/`. Open the chart HTML files in a browser; the bundled Plotly JavaScript allows them to render offline.

The analysis is limited to the configured event types, perils, and states in `config/config.yaml`. It is not a national exposure-adjusted estimate or an insured-loss analysis. See `assumption.md` for details.
