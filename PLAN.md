# Work plan

## Current checkpoint

Current scenario has 1,508 ledger entries and ₹58.69 lakh recorded sales, ending on 30 June 2026 to keep the final monthly period complete. Daily demand variation was moderately reduced for a steadier mid-size profile. The baseline database and all 30 weekly forecast series have been rebuilt with the partial final week excluded. Model selection uses validation WAPE with a 5% ML improvement hurdle; both requested-horizon and full-holdout scores are reported. See `HANDOFF.md` for final metrics and remaining visual review.

## Ordered steps

1. Preserve the dated source, database and artifact backup before any data rebuild. **Completed:** `tmp/pre_partial_period_cleanup_20261214/` and earlier snapshots.
2. Verify city references and price sources; keep named projects separate from transactions. **Completed.**
3. Generate the fixed-seed demand, period prices, grouped invoices, dated receipts and daily forecast history. **Completed:** 1,508 rows, ₹58.69 lakh sales.
4. Rebuild the baseline database after checking it contains no operator entries; retrain all series from daily history. **Completed:** 30 site/material series, model version 1.8.
5. Update current business decisions and handoff documents with checked counts and scores. **Completed:** 30-day WAPE 42.26%, full 16-week WAPE 51.35%, nominal 90% interval coverage 72.29%.
6. Run focused data/API checks and automated tests; inspect the local app if browser access is available. **Completed:** 20 tests pass, JavaScript syntax passes, forecast and dashboard APIs agree with current records. Visual browser refresh remains unverified.
7. Record completion, any remaining visual review, and continuation steps in `HANDOFF.md` and `CONTINUE_PROMPT.md`.

## Checks

- Ledger dates and event types reconcile; the event cap is 3,000; site/material stock never becomes negative; price and cost values are positive and consistent with each event's date.
- Total sales remain close to ₹60 lakh without changing date-based item prices; transaction frequency is reduced through monthly invoice consolidation.
- Generated sales use generic project archetypes and plausible grouped invoice references. Public project names remain independently source-linked context, with no implied ledger attribution.
- Stock, receipts, low-stock status, incoming orders, valuation and forecast values reconcile across API and interface.
- Forecast evaluation is chronological, retains naive baselines, keeps the final holdout out of model selection, and reports real current metrics including errors and interval coverage.
- Run Python tests, syntax checks and focused API/UI checks. Only claim visual acceptance for the pages and viewports actually inspected.

## Cleanup rules

- No Git commands; the workspace plan prohibits them.
- Preserve backups and the canonical ledger/context artifacts. Never reset a database that may contain operator activity.
- Verify imports, runtime paths, tests and deployment references before removing any file. Keep model binaries that the application uses.
- Stop any active server before changing its SQLite database. Never delete an active database or its WAL/SHM sidecars.
- Do not deploy, publish, commit, push or transmit project data.

## Stop points

- Stop before a reset if database ownership or contents are uncertain; report the exact uncertainty.
- Stop before attributing activity to a real project unless a public or user-provided source proves the relationship.
- Stop before claiming price accuracy beyond the available dated public references; invoice-level verification requires supplier records.
- Stop before claiming visual acceptance if an inspected page, viewport or check failed.
