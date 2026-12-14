# Handoff — 14 December 2026

## Current build

- Mid-size scenario spans 1 April 2024–30 June 2026, with 1,508 ledger entries and ₹58.69 lakh total sales.
- Ledger counts: 809 monthly sales lines, 627 individually dated receipts, 42 annual adjustment summaries, and 30 opening balances. It covers five materials at six Dehradun locations. Daily history retains 24,630 site/material observations.
- Period-indexed price methodology is retained. The scenario now has moderately reduced day-level and shared weekly demand variation for a steadier mid-size pattern; prices were not scaled to hit revenue.
- The baseline database has been rebuilt from the current ledger. Inventory roll-forward checks show no negative site/material balances.
- Model version 1.8 was trained on all 30 weekly series with the partial terminal week excluded. The requested 30-day horizon (five weekly buckets) has **42.26% WAPE**. The complete 16-week recursive holdout has **51.35% WAPE**. Nominal 90% interval coverage on the selected full holdouts is **72.29%**. Aggregate 20 mm remains the weakest 30-day material series at 60.75% WAPE; see `artifacts/evaluation.json`.
- Model candidates are selected by pre-holdout validation WAPE. ML must beat Naive by at least 5%; otherwise the best simple baseline is selected. The final holdout remains separate from model selection.
- The immediate pre-scale-correction snapshot is `tmp/pre_revenue_60lakh_fix_20261214/`; prior snapshots are `tmp/pre_forecast_tune_20261214/` and `tmp/pre_mid_company_20261214/`.

## Forecasting changes

- Validation selection now matches the relative-error measure displayed to users.
- The selection rule keeps a simple baseline when an ML gain is less than 5% on validation.
- Each model result now reports requested-horizon WAPE alongside full-holdout WAPE. Saved assessments recompute the horizon score for the user's selected horizon.
- Future forecasts saved by the training workflow now use its 30-day default horizon.
- The forecast comparison screen labels the validation measure and shows both forecast-horizon and full-holdout WAPE.
- The ledger cutoff is 30 June, avoiding a misleading two-day final month; the last incomplete week is excluded from training.

## UI work

- Preserved the charcoal/amber/teal identity and seven-page workflow.
- The dashboard is shorter, has expandable risk/reorder details, and separates unlike material units in demand charts. It defaults to the full reporting period to show the company-scale revenue total.
- Local browser refresh for the latest source could not be confirmed from this workspace; refresh the app before claiming visual acceptance.

## Limits and follow-up

- The 30-day horizon is the most relevant current service default. The longer recursive score is weaker and should remain visible to set expectations. Fulfilled demand is censored during stockouts; forecast scores do not guarantee future accuracy.
- Public Dehradun project references remain sourced city context only, not customer or transaction attribution. Period prices are estimates rather than local historical supplier quotes; see `docs/PRICE_REFERENCES.md`.
- The full test suite and JavaScript syntax checks pass. The dashboard API and saved forecast loader were verified against the current build.
- No operator-entered transactions were present before the database rebuild. No Git commands were used. Nothing was deployed or published.
