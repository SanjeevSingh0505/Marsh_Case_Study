# NOAA and FEMA Storm Risk Case Study

This project downloads NOAA storm-event and FEMA disaster-declaration data, prepares an enriched NOAA dataset, and produces peril metrics and interactive charts for 2013-2023.

## Data engineering flow

```text
NOAA Storm Events index
    -> data/raw/noaa/                 Original yearly gzip CSVs
    -> NOAA preprocessing             Filter perils/states; parse damage
    -> data/enriched/                 Cleaned NOAA Parquet
    -> NOAA metric analysis
       -> data/curated/               Metric Parquet tables
       -> analysis_output/            Interactive Plotly charts

FEMA Disaster Declarations API
    -> data/raw/fema/                 Paginated API results as CSV
```

The FEMA download is a separate ingestion flow. It currently does not join FEMA declarations to NOAA events or feed the NOAA metric notebook.

## Project layout

| Path | Purpose |
| --- | --- |
| `config/config.yaml` | Source URLs, analysis years, peril/event/state filters, data paths, and download settings. |
| `data/raw/noaa/` | Original NOAA yearly `StormEvents_details` gzip CSV files. |
| `data/raw/fema/` | FEMA `DisasterDeclarationsSummaries.csv` downloaded from the API. |
| `data/enriched/` | Filtered and cleaned NOAA dataset, stored as `noaa_storm_events.parquet`. |
| `data/curated/` | Analysis-ready metric tables, each stored as a separate Parquet file. |
| `analysis_output/` | Interactive chart HTML files and the shared Plotly JavaScript runtime. |
| `notebook/` | Jupyter notebooks for NOAA/FEMA ingestion, NOAA processing, and metric analysis. |
| `src/noaa_storm_events/` | Shared configuration, project-path, and damage-parsing helpers. |
| `src/` | Reusable NOAA and FEMA ingestion/preprocessing Python scripts. |
| `memo.html` | Plain-English summary of the risk findings. |
| `assumption.md` | Data-source and damage-parsing assumptions. |

## Setup

Use Python 3.10 or newer. From this project directory, create and activate a virtual environment and install the project dependencies:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e .
python -m pip install ipykernel
```

Open this directory as the VS Code workspace. Select the `.venv` Python interpreter as the notebook kernel. The project dependencies include pandas, PyYAML, PyArrow, Plotly, and nbformat; `ipykernel` enables that environment to run notebooks.

## Run the pipeline

Run notebook cells from top to bottom:

1. **`notebook/noaa_data_ingestion.ipynb`** - Reads the NOAA file index, selects the latest listed details CSV for each configured year, and downloads it to `data/raw/noaa/`. Existing non-empty files are reused.
2. **`notebook/fema_data_ingestion.ipynb`** - Optional, independent FEMA ingestion. Pages through the API using the configured page size and verifies the downloaded record count before saving the CSV.
3. **`notebook/noaa_data_preprocessing.ipynb`** - Loads NOAA gzip CSVs, applies the configured event-type and state filters, converts `DAMAGE_PROPERTY` and `DAMAGE_CROPS` to numeric dollars, and writes the enriched Parquet file.
4. **`notebook/noaa_exploratory_analysis.ipynb`** - Reads the enriched Parquet, calculates metrics, exports curated Parquet tables to `data/curated/`, and saves interactive charts to `analysis_output/`.

The analysis notebook creates annual event counts and damage totals by peril, annual damage by type, event counts by state/year, state totals, state/year heatmap data, seasonality metrics, and average reported damage per event. Its export cells write the tables and charts when the notebook is run.

## Outputs

Curated tables include `annual_event_count_peril.parquet`, `annual_total_damage.parquet`, `annual_damage_long.parquet`, `events_per_state_year.parquet`, `state_totals.parquet`, `state_year_counts.parquet`, `seasonality_profile.parquet`, `seasonality_plot_data.parquet`, and `average_damage_per_event.parquet`.

Open the `.html` files under `analysis_output/` in a browser to explore the Plotly charts. The local `plotly.min.js` file lets the charts render without fetching the library from a CDN.

## Analysis scope and assumptions

The analysis years, event types, and states are controlled by `config/config.yaml`. It is a filtered NOAA sample, not a national exposure-adjusted loss study. Damage values with `K`, `M`, and `B` suffixes are interpreted as thousands, millions, and billions of dollars. Blank damage remains null; explicit zero remains zero. See `assumption.md` for additional source and parsing assumptions.
