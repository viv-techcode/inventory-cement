# Product and data decisions

## Business scale and accounting

- The app models six Dehradun supply locations and five SKUs: Clay Bricks (piece), OPC Cement (50 kg bag), TMT Fe500D 12 mm (kg), River Sand (m³), and Aggregate 20 mm (m³).
- Use a mid-size company scale: no more than 3,000 ledger entries and about ₹60 lakh total sales over the displayed period. The current build has 1,508 entries and ₹58.69 lakh in sales. Preserve period-indexed item pricing and meet the scale through volume and invoice consolidation.
- Consolidate monthly sales by site, material and customer invoice; retain the original dated goods receipts, and keep daily demand rows for weekly model training. Consolidated invoice quantities must still pass the inventory roll-forward check.
- The current ledger spans 1 April 2024–30 June 2026. Ledger rows, prices, project patterns, weather and forecasts are generated planning records; they are not evidence of a merchant's actual transactions.
- House/renovation, apartment, school, hospital and office archetypes shape demand sizes and material profiles. Publicly documented Dehradun projects appear in a separate source-linked context panel only. No synthetic receipt, customer, revenue or forecast is assigned to a named real project.
- Treat ledger prices as date-indexed, ex-GST planning estimates, not exact period supplier quotes. Cement and steel annual trends use national WPI values; brick and bulk-material trends use disclosed scenario assumptions. Source anchors and conversions are documented in `docs/PRICE_REFERENCES.md`.
- The canonical event ledger drives openings, sales, receipts and adjustments. Posted operational transactions stay in the database and do not silently change the historical training ledger.
- Inventory value and cost of goods sold use recorded weighted-average acquisition cost. Reconcile units and transaction arithmetic across inventory, reports and API.

## Machine learning

- Use chronological evaluation with naive baselines. Candidate selection uses past validation folds; preserve a final untouched test window.
- Train from the daily site/material history so ledger invoice consolidation does not reduce the number of weekly demand observations. Keep scores tied to the latest source hash.
- Select models by validation WAPE, matching the relative-error score shown to users. Require an ML model to improve validation WAPE by at least 5% over Naive; otherwise retain the best simple baseline. Report both requested-horizon WAPE and full-holdout WAPE.
- Daily and shared weekly demand variability are set to a moderate level for the steady mid-size operating scenario. A model score is never tuned by altering holdout values after evaluation.
- Report native-unit MAE/RMSE, WAPE, bias and interval coverage per series/material, and define macro aggregation. Update score claims only after a complete retraining run on the current source hash.
- Forecast scores on generated data do not establish future performance. Fulfilled sales censor demand during stockouts. Prediction intervals are empirical estimates and may be under-calibrated.
- Replenishment combines selected forecast demand with observed demand and receipt lead-time variability. Keep manual alerts separate; honor pack size, capacity and eligible incoming-order rules.

## Interface and maintenance

- Preserve the seven-page workflow and existing visual identity; retain clear provenance and planning-scenario disclosure so viewers can distinguish modeled activity from actual business records.
- Use source links and dates for named project context and price references. Do not imply private construction progress or buyer relationships.
- Keep canonical data, price methodology, project context, current model artifacts, runtime code, tests and these continuation documents. Back up before any database rebuild; never overwrite operator-entered data.
