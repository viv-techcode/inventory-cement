# Data Card

## Coverage and provenance

- File: `data/construction_materials_ledger.csv`
- Current mid-size build: 1,508 events covering 1 April 2024 through 30 June 2026 (below the 3,000-entry cap).
- The ledger records 809 monthly sales lines, 627 individually dated purchase receipts, 42 annual adjustment summaries, and 30 opening balances.
- Total recorded sales revenue is ₹58.69 lakh across the full period, close to the ₹60 lakh target. Date-indexed material price methodology is retained; operating volume sets company scale.
- Scope: six Dehradun supply locations and five sellable materials.
- Events include opening balances, sales, purchase receipts and stock adjustments.
- Monthly invoice lines consolidate operating sales. Daily activity remains in `data/daily_demand.csv` for weekly forecast training, preserving 24,630 daily site/material observations. Day-level and shared weekly demand variation are moderated for a steadier mid-size operating profile.
- Prices are date-indexed estimated INR per ledger unit, ex-GST; they are not recovered supplier invoices. See [dated price assumptions](PRICE_REFERENCES.md).
- Activity is generated for a planning demonstration. Named public projects shown in the app are city context only; no ledger event, price or forecast is attributed to them.

## Materials and units

| Material | Ledger unit |
|---|---|
| Clay Bricks | piece |
| OPC Cement | 50 kg bag |
| TMT Fe500D 12 mm | kg |
| River Sand | m³ |
| Aggregate 20 mm | m³ |

## Columns

| Column | Meaning |
|---|---|
| event_id | Stable ledger event identifier |
| date | Calendar date of the event |
| site | Dehradun supply location |
| material | Sellable SKU |
| unit | Unit used by the SKU |
| quantity | Units moved; adjustments may be signed |
| unit_price | INR per unit; sale price or reference value |
| unit_cost | INR per unit acquisition cost |
| document_reference | Scenario invoice, PO, GRN, opening, or adjustment reference |
| counterparty | Scenario customer/supplier or balance/adjustment description |
| event_type | Opening balance, sale, purchase receipt, or adjustment |

## Known limitations

The ledger represents fulfilled quantities, so it cannot reveal demand that was lost during stockouts. Project types and delivery patterns are modeled archetypes; they do not identify real buyers. Construction prices vary by grade, brand, taxes, freight and supplier. The public WPI series is a national wholesale proxy, and the PWD schedule is a rate reference, not a local invoice archive. Forecast scores describe a retrospective chronological holdout on this generated series and do not establish future accuracy.

## Quality checks

The scenario builder validates date coverage, event categories and nonnegative running stock. The application exposes reconciliation and data-quality summaries. Rebuilds use a fixed random seed; model metrics must be regenerated after changing the source ledger.
