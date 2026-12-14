# Dated price assumptions

The ledger uses estimated INR per SKU unit, ex-GST. These are date-indexed planning benchmarks, not historical supplier invoices or verified Dehradun retail quotations. No invoice-level price archive was available to recover actual prices for each past transaction.

## Method

The scenario anchor is 1 April 2024. The generator applies annual relative factors and interpolates between 1 April reference points. Cement factors use the all-India Wholesale Price Index (WPI) annual-average series for cement, lime and plaster: 137 for FY2023–24, 134 for FY2024–25, and 132 for FY2025–26. Steel uses the WPI steel index: 138, 136, and 132 for those years. These national wholesale indices are proxies and do not establish local retail changes.

For clay bricks and bulk materials (river sand and aggregate), the builder uses conservative scenario factors of 1.025 for FY2024–25 and 1.05 (bulk) / 1.04 (clay) for FY2025–26 because a comparable public historical Dehradun price series was not located. Daily prices can also vary with generated supplier/order conditions. They should not be interpreted as observed market quotes.

The anchor levels and pack/unit conversions are scenario inputs informed by the Uttarakhand PWD FY2024–25 Schedule of Rates and available public market references. PWD schedule rates are not equivalent to a supplier's delivered invoice price. Taxes, freight, grade, brand and exact delivery location can change a real quote.

## Materials and ledger units

| Material | Ledger unit | Price basis |
|---|---|---|
| Clay Bricks | piece | individual red clay brick |
| OPC Cement | 50 kg bag | one bag |
| TMT Fe500D 12 mm | kg | one kilogram |
| River Sand | m³ | one cubic metre; tonne-to-volume conversion is an assumption |
| Aggregate 20 mm | m³ | one cubic metre; density/conversion is an assumption |

## References

- [Uttarakhand PWD Schedule of Rates portal](https://mis.pwduk.in/pwd/sor) — state and district schedules, including FY2024–25 revisions.
- [Economic Survey 2024–25, Table 4.2](https://www.indiabudget.gov.in/budget2025-26/economicsurvey/doc/stat/tab4.2.pdf) — annual WPI index values for cement/lime/plaster and steel used above.

To replace these estimates with actual period prices, import dated supplier invoices with SKU, unit, tax treatment, freight and delivery location. Preserve the source documents and distinguish invoice prices from the benchmark series.
