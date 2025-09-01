# ML Financial Analysis Project

## 🏦 Overview

The ML Financial Analysis Project automates financial insights for Nifty100 companies. It fetches data from an API, runs a lightweight ML-based analyzer, and presents results via an interactive Streamlit dashboard and a simple CLI. Results can be stored locally (JSON) and exported to CSV.

- **Web UI**: Streamlit app with Dashboard, Single Analysis, Batch Analysis, Portfolio View, and Settings
- **CLI**: Quick commands for single/batch analysis and diagnostics
- **Storage**: Local JSON by default; MySQL placeholders included for future use
- **Excel Integration**: Loads Nifty100 company IDs from an Excel file (auto-download with fallback)

## ✨ Features

- **Real-time data fetching** from StockTicker-style API
- **ML-style analysis** with pros/cons and overall score (0–100)
- **Batch processing** with progress tracking and rate limiting
- **Portfolio metrics** and comparison charts
- **CSV export** and shareable text reports
- **Robust handling** for API errors, retries, and logging

## 📁 Project Structure

```
ML Project Overview/
├── README.md                      # You are here
├── analysis_results.json          # Local storage (created at runtime)
├── financial_analysis_export.csv  # CSV export (created at runtime)
├── nifty100_processing.log        # Excel processing log (runtime)
├── workspace/
│   └── streamlit_template/
│       ├── app.py                 # Streamlit web app
│       ├── terminal_cli.py        # Command-line interface
│       ├── api_client.py          # API integration
│       ├── ml_analyzer.py         # ML analysis logic
│       ├── database.py            # JSON storage manager (+ MySQL placeholders)
│       ├── excel_reader.py        # Nifty100 Excel loader (auto-download)
│       ├── utils.py               # UI helpers, reporting, metrics
│       ├── config.py              # API/thresholds/db configuration
│       ├── requirements.txt       # Dependencies
│       └── README.md              # Module-level documentation
└── cover/                         # (Optional) assets
```

## 🧰 Prerequisites

- Python 3.8+
- Internet access (for API and Excel download)
- MySQL optional (future integration; JSON used by default)

## ⚙️ Setup

1. Create and activate a virtual environment
   ```bash
   python -m venv .venv
   # Windows PowerShell
   .venv\Scripts\Activate.ps1
   # macOS/Linux
   source .venv/bin/activate
   ```
2. Install dependencies
   ```bash
   pip install -r workspace/streamlit_template/requirements.txt
   ```

## 🔧 Configuration

Edit `workspace/streamlit_template/config.py`:

```python
API_BASE_URL = "https://bluemutualfund.in/server/api/company.php"
API_KEY = "<your_api_key_here>"  # Replace before running

# Excel source (auto-downloads if missing)
NIFTY100_EXCEL_LOCAL_PATH = "Nifty100Companies.xlsx"

# Analysis thresholds
PROS_THRESHOLD = 10.0
CONS_THRESHOLD = 10.0

# Optional (future MySQL integration)
DB_CONFIG = {"host": "localhost", "user": "root", "password": "", "database": "financial_analysis", "table": "ml"}
```

Notes:
- The Excel file is downloaded automatically to `NIFTY100_EXCEL_LOCAL_PATH`. If download fails, place the file at that path manually.
- Do not commit real API keys. Prefer environment-specific configs.

## 🚀 Run

### Streamlit Web App

Option A (recommended – run from the app folder):
```bash
cd workspace/streamlit_template
streamlit run app.py
```

Option B (from repo root):
```bash
streamlit run workspace/streamlit_template/app.py
```
Then open http://localhost:8501

### CLI
```bash
cd workspace/streamlit_template

# Single company
python terminal_cli.py --company TCS

# Batch of specific companies
python terminal_cli.py --batch TCS HDFCBANK DMART

# All Nifty100 (slower)
python terminal_cli.py --all

# Portfolio summary / diagnostics
python terminal_cli.py --portfolio
python terminal_cli.py --test
```

## 💾 Data & Exports

- **Local storage**: JSON file `analysis_results.json` is created in the current working directory when running the app/CLI.
- **CSV export**: Use the Dashboard action; file `financial_analysis_export.csv` is generated in the working directory.

## 🧭 How It Works (Brief)

- `api_client.py`: Fetches company data via HTTP (GET with `id` and `api_key`).
- `ml_analyzer.py`: Extracts or synthesizes key metrics, computes pros/cons, and a score.
- `database.py`: Persists results to JSON; provides summary, CSV export, and clearing utilities.
- `excel_reader.py`: Ensures the Nifty100 Excel is available and extracts company IDs.
- `app.py`: Streamlit UI with Dashboard, Single, Batch, Portfolio, and Settings pages.

## 🛠 Troubleshooting

- Excel download fails: Place `NIFTY100_EXCEL_LOCAL_PATH` manually and rerun.
- No data showing: Verify `API_KEY` and network access.
- CSV not generated: Ensure some analyses exist and you have write permissions.
- JSON file location: It is created where you run the command (repo root vs app folder).

## 🔐 Security

- Replace the default `API_KEY` in `config.py` with your own. Avoid committing secrets.
- Consider using environment variables or a separate, untracked config for production.

## 📄 License

Internal or project-specific license. Add terms if distributing.

---
Tip: A repository info file `.zencoder/rules/repo.md` is missing. I can auto-generate it to improve future assistance—let me know if you want me to create it.