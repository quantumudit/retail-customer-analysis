# Data Directory

This directory stores all raw, intermediate, cleaned, and analysis-ready datasets for **Retail Customer Analysis**, generated from the [UCI Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii) dataset.

> **Git Policy:** All downloaded archives, raw spreadsheets, and generated CSV files inside `data/` (~281 MiB total) are **gitignored** because they are deterministically reproduced by the ETL pipeline. Only [`README.md`](./README.md) and [`DICTIONARY.md`](./DICTIONARY.md) are tracked in version control; the subdirectories below are created automatically at runtime.

For column-level definitions, data types, and cleaning/transformation rules across every stage, see **[`DICTIONARY.md`](./DICTIONARY.md)**.

---

## Directory Structure

Running the ETL pipeline populates `data/` with the following hierarchy:

```text
data/
├── README.md                        # Directory overview, lineage, and regeneration guide (tracked)
├── DICTIONARY.md                    # Column schemas, data types, and business rules (tracked)
├── external/                        # Stage 01: Downloaded source archive (gitignored)
│   └── online_retail_ii.zip         # Original ZIP archive fetched from UCI (~43.5 MiB)
├── raw/                             # Stage 01: Extracted unmodified source files (gitignored)
│   └── online_retail_II.xlsx        # Two-sheet Excel workbook (~43.5 MiB)
├── interim/                         # Stage 01: Per-sheet raw CSV exports (gitignored)
│   ├── year_2009_2010.csv           # Sheet "Year 2009-2010" — 525,461 rows × 8 cols (~44.3 MiB)
│   └── year_2010_2011.csv           # Sheet "Year 2010-2011" — 541,910 rows × 8 cols (~45.5 MiB)
├── processed/                       # Stage 03: Consolidated & cleaned transactions (gitignored)
│   └── online_retail_data.csv       # 805,620 rows × 9 cols (~68.7 MiB)
└── final/                           # Stage 03: Analysis-ready customer dataset (gitignored)
    └── online_retail.csv            # 805,531 rows × 6 cols (~35.8 MiB)
```

---

## Pipeline Lineage & File Details

| Layer | File Path | Rows × Cols | Size | Produced By | Description |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **External** | `data/external/online_retail_ii.zip` | — | 43.5 MiB | `DataIngestion.download_data()` | Compressed source archive streamed over HTTPS from the UCI Machine Learning Repository. |
| **Raw** | `data/raw/online_retail_II.xlsx` | 2 sheets | 43.5 MiB | `DataIngestion.save_dataset()` | Unmodified Excel workbook extracted from `online_retail_ii.zip` (`Year 2009-2010` and `Year 2010-2011`). |
| **Interim** | `data/interim/year_2009_2010.csv`<br>`data/interim/year_2010_2011.csv` | 525,461 × 8<br>541,910 × 8 | 44.3 MiB<br>45.5 MiB | `DataIngestion.save_dataset()` | Direct 1:1 CSV conversions of each worksheet (`1,067,371` combined raw records). Schema documented in [`DICTIONARY.md` — Raw / Interim Schema](./DICTIONARY.md#1-raw--interim-schema). |
| **Processed** | `data/processed/online_retail_data.csv` | 805,620 × 9 | 68.7 MiB | `DataPreprocessor.save_processed_data()` | Concatenated dataset with nulls and cancelled invoices (`C*`) removed, timestamps split into date/time, types cast, and `snake_case` column names. See [`DICTIONARY.md` — Processed Schema](./DICTIONARY.md#2-processed-schema-online_retail_datacsv). |
| **Final** | `data/final/online_retail.csv` | 805,531 × 6 | 35.8 MiB | `DataPreprocessor.save_processed_data()` | Filtered to positive revenue rows (`sales_amount > 0`) with derived line-item `sales_amount` for cohort, retention, churn, and customer analytics. See [`DICTIONARY.md` — Final Analysis Schema](./DICTIONARY.md#3-final-analysis-schema-online_retailcsv). |

---

## Source Dataset Provenance

- **Dataset:** Online Retail II (UCI Machine Learning Repository, ID `502`)
- **URL:** https://archive.ics.uci.edu/dataset/502/online+retail+ii
- **Coverage:** `2009-12-01` to `2011-12-09` (two years of real e-commerce transactions)
- **Domain:** UK-based, registered non-store online retailer selling unique all-occasion giftware, with a large wholesale customer base
- **License:** Creative Commons Attribution 4.0 International (`CC BY 4.0`)

---

## How to Generate or Refresh the Data

Run the full ingestion and preprocessing pipeline from the repository root:

```powershell
just run
# or directly via uv:
uv run rca-etl
```

- All target subdirectories (`external/`, `raw/`, `interim/`, `processed/`, `final/`) are created automatically via [`config/configs.yaml`](../config/configs.yaml).
- If `data/external/online_retail_ii.zip` already exists locally and `download_status: False` in [`config/configs.yaml`](../config/configs.yaml), the network download is skipped and downstream files are regenerated from the cached archive. Set `download_status: True` (or delete `data/external/online_retail_ii.zip`) to force a fresh download.
