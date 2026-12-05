# Data Dictionary

Column definitions, data types, domain semantics, and transformation rules for the **UCI Online Retail II** dataset across each pipeline stage. For directory layout, file sizes, and regeneration commands, see **[`README.md`](./README.md)**.

---

## Domain & Business Rules

- **Merchant profile:** UK-based non-store online giftware retailer operating between `2009-12-01` and `2011-12-09`; many buyers are repeat wholesale customers.
- **Granularity:** One row represents a **single product line item within an invoice** (an invoice with `N` distinct items spans `N` rows sharing the same invoice number, customer, and timestamp).
- **Currency:** All monetary values (`Price`, `price`, `sales_amount`) are denominated in **British Pounds Sterling (GBP, £)**.
- **Cancellations:** Invoices prefixed with `'C'` (e.g., `C489449`) indicate audit/order cancellations and carry negative `Quantity` values.
- **Guest / unattributed checkouts:** ~22.8% of raw rows (`243,007` of `1,067,371`) have a missing `Customer ID` and cannot be linked to longitudinal customer cohorts.

---

## 1. Raw & Interim Schema

- **Files:** `data/raw/online_retail_II.xlsx`, `data/interim/year_2009_2010.csv`, `data/interim/year_2010_2011.csv`
- **Volume:** `1,067,371` total rows (`525,461` + `541,910`) × `8` columns
- **Validation config:** [`config/schema.yaml`](../config/schema.yaml)

> **Naming note:** The UCI webpage documentation uses Online Retail I column labels (`InvoiceNo`, `UnitPrice`, `CustomerID`), whereas the actual Online Retail II workbook headers are `Invoice`, `Price`, and `Customer ID` as listed below.

| Column | Pandas Dtype | Kind | Description & Edge Cases |
| :--- | :--- | :--- | :--- |
| `Invoice` | `str` (`StringDtype`) | Nominal ID | 6-digit invoice identifier uniquely assigned to each transaction. Prefixed with `'C'` for cancelled transactions (and `'A'` for rare bad-debt adjustments). |
| `StockCode` | `str` (`StringDtype`) | Nominal ID | 5-digit product/item code uniquely assigned to each distinct SKU (occasionally followed by a letter suffix for color/variant, or non-merchandise codes such as `POST`, `M`, `DOT`). |
| `Description` | `str` (`StringDtype`) | Text | Product (item) name. Contains minor nulls (`4,382` rows) on unattributed inventory adjustments. |
| `Quantity` | `int64` | Numeric | Units of the product purchased per transaction line. Negative on cancelled (`C*`) or inventory-damaged rows. |
| `InvoiceDate` | `str` / `datetime64[ns]` | Timestamp | Date and time when the transaction was generated (`YYYY-MM-DD HH:MM:SS`). |
| `Price` | `float64` | Monetary (£) | Unit price per item in GBP (£). Occasionally `0.0` for promotional/complimentary items or negative on bad-debt rows. |
| `Customer ID` | `float64` | Nominal ID | 5-digit integral identifier uniquely assigned to each customer (read as `float64` in raw CSVs due to `NaN` values). |
| `Country` | `str` (`StringDtype`) | Categorical | Name of the country where the customer resides (predominantly `United Kingdom`, plus 40 international markets). |

---

## 2. Processed Schema (`online_retail_data.csv`)

- **File:** `data/processed/online_retail_data.csv`
- **Volume:** `805,620` rows × `9` columns
- **Component:** [`src/rca/core/components/data_preprocessor.py`](../src/rca/core/components/data_preprocessor.py) (`DataPreprocessor.clean_data`)

### Transformations Applied
1. Drop any row containing null values (`dropna(how="any")`), removing unattributed guest transactions (`Customer ID` null).
2. Exclude cancelled transactions where `Invoice` starts with `'C'`.
3. Split `InvoiceDate` into calendar date (`invoice_date`) and time-of-day (`invoice_time`), then drop `InvoiceDate`.
4. Cast identifiers to compact integer/string types and standardize all headers to `snake_case`.

| Column | Pandas Dtype | Source Column | Description |
| :--- | :--- | :--- | :--- |
| `invoice_no` | `int32` | `Invoice` | Numeric 6-digit invoice number (non-cancelled transactions only). |
| `stock_code` | `string` | `StockCode` | Distinct product/SKU code. |
| `customer_id` | `int32` | `Customer ID` | Unique 5-digit customer identifier (non-null). |
| `invoice_date` | `datetime64[ns]` | `InvoiceDate` | Calendar date of transaction (`YYYY-MM-DD`). |
| `invoice_time` | `object` (`time`) | `InvoiceDate` | Time of day of transaction (`HH:MM:SS`). |
| `description` | `string` | `Description` | Product description. |
| `country` | `string` | `Country` | Customer's country of residence. |
| `quantity` | `int64` | `Quantity` | Positive unit quantity ordered on the line item. |
| `price` | `float64` | `Price` | Unit price in GBP (£). |

---

## 3. Final Analysis Schema (`online_retail.csv`)

- **File:** `data/final/online_retail.csv`
- **Volume:** `805,531` rows × `6` columns
- **Component:** [`src/rca/core/components/data_preprocessor.py`](../src/rca/core/components/data_preprocessor.py) (`DataPreprocessor.clean_data`)

### Transformations Applied
1. Compute line-item revenue: `sales_amount = round(price * quantity, 2)`.
2. Filter strictly to revenue-generating rows (`sales_amount > 0`), dropping `89` zero-price complimentary/adjustment rows.
3. Retain only the 6 customer- and transaction-level columns required for cohort, retention, churn, and revenue analysis.

| Column | Pandas Dtype | Description |
| :--- | :--- | :--- |
| `invoice_no` | `int32` | 6-digit invoice identifier. |
| `customer_id` | `int32` | 5-digit unique customer identifier. |
| `invoice_date` | `datetime64[ns]` | Transaction date (`YYYY-MM-DD`). |
| `country` | `string` | Customer's country of residence. |
| `quantity` | `int64` | Units purchased on the line item (`> 0`). |
| `sales_amount` | `float64` | Total line-item revenue in GBP (£), `round(price * quantity, 2) > 0`. |
