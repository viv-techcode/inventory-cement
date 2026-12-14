# Continue this project

Continue Doon Ridge Materials in this workspace; the local app is `http://127.0.0.1:8000/`. Read `PLAN.md`, `DECISIONS.md`, and `HANDOFF.md` first.

Current mid-size scenario: 1,508 ledger entries and ₹58.69 lakh sales from 1 April 2024 to 30 June 2026. There are 809 monthly sales lines, 627 individually dated purchase receipts, 42 annual adjustment summaries, and 30 opening balances across five SKUs and six Dehradun locations. Daily history has 24,630 observations. Dated price methodology remains intact; day-level demand variation is moderately lower for a steadier operating profile.

Forecast model version 1.8 was trained on 30 weekly series, excluding the partial terminal week. For the 30-day default horizon (five weekly buckets), selected macro WAPE is 42.26%; over the full 16-week recursive holdout it is 51.35%. Selected nominal 90% interval coverage is 72.29%. Selection uses pre-holdout validation WAPE and requires an ML model to beat Naive by at least 5%, otherwise the best simple baseline remains selected. Aggregate 20 mm is currently the weakest 30-day series at 60.75% WAPE. Keep both horizon scores visible and use `artifacts/evaluation.json` for current metrics.

The ledger roll-forward is nonnegative. The dashboard defaults to the full history and the forecast panel reports horizon WAPE alongside full-holdout WAPE. Existing visual design is preserved. The latest browser rendering still needs refresh and inspection because local preview access failed.

Backups: `tmp/pre_partial_period_cleanup_20261214/`, `tmp/pre_revenue_60lakh_fix_20261214/`, `tmp/pre_forecast_tune_20261214/`, and `tmp/pre_mid_company_20261214/`. Preserve them. Do not use Git commands, delete backups, reset uncertain data, deploy, publish or transmit project data. Update this handoff after verified changes.
