# Doon Ridge Materials

Inventory, purchasing, sales and weekly demand planning for six Dehradun locations.

## Application

FastAPI serves the API and static frontend. SQLAlchemy stores operational records in SQLite. On first startup, the app initializes an empty database from `data/construction_materials_ledger.csv`. Operator-entered sales and purchase receipts stay in the database and are not silently appended to historical training data.

The canonical ledger covers 1 April 2024–30 June 2026 and contains five SKUs: Clay Bricks (piece), OPC Cement (50 kg bag), TMT Fe500D 12 mm (kg), River Sand (m³), and Aggregate 20 mm (m³). The mid-size scenario has 1,508 events across six locations and ₹58.69 lakh in total recorded sales. Monthly invoices keep the ledger below 3,000 entries; period-indexed price assumptions are retained. Daily activity remains available for forecast training. See [the dataset card](docs/DATASET_CARD.md) for scope and [price assumptions](docs/PRICE_REFERENCES.md) for period-indexed benchmarks and their limits.

Sales, receipts, stock adjustments and opening balances drive inventory. Inventory value and cost of goods sold use recorded weighted-average acquisition cost. Reorder calculations combine the selected saved forecast with observed demand and receipt lead-time variability, configured service level, pack size and capacity rules.

## Forecasting

Run offline training with `python -m inventory_app.training`. It evaluates chronological candidate models against naive baselines, persists per-series metrics and forecasts, and writes `artifacts/model_metrics.json` and `artifacts/evaluation.json`. The validation selects among candidates before a fixed final test period. Scores must be read from the current evaluation artifacts; do not copy old metric claims into documentation after the ledger changes.

Errors are retrospective results on a generated ledger. They are not proof of future performance. Stockout periods censor unfilled demand, and nominal prediction bands may be under-calibrated. Review per-material native-unit error, WAPE, bias and interval coverage before interpreting any aggregate score.

## Run locally

Python 3.11 is required.

```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m scripts.reset_database
python -m inventory_app.training
uvicorn api.main:app --host 127.0.0.1 --port 8000
```

Open `http://127.0.0.1:8000/`. `AS_OF_DATE` defaults to the latest ledger date. Set `INVENTORY_DB_URL` to use a separate SQLite database. Stop the server before restoring a database with `python -m scripts.reset_database`.

Run checks with `python -m pytest -q`. See [DEMO_SCRIPT.md](DEMO_SCRIPT.md) for a sale-to-receipt walkthrough and [docs/PRESENTATION_GUIDE.md](docs/PRESENTATION_GUIDE.md) for the feature map.
