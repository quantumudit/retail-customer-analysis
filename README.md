# Retail Customer Analysis

End-to-end Python ETL pipeline and customer cohort analytics built on the **[UCI Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii)** dataset (`1,067,371` e-commerce line-item transactions from a UK-based giftware wholesaler between December 2009 and December 2011).

---

## Architecture & Pipeline Flow

```mermaid
flowchart LR
    UCI["UCI Online Retail II<br/>(ZIP Archive)"] --> S1["Stage 01: Data Ingestion<br/>Download & Excel-to-CSV"]
    S1 --> INT[("data/interim/*.csv<br/>1,067,371 rows x 8 cols")]
    INT --> S2["Stage 02: Data Validation<br/>Schema & Dtype Checks"]
    S2 --> S3["Stage 03: Data Preprocessor<br/>Clean, Typecast & Derive Sales"]
    S3 --> PROC[("data/processed/<br/>805,620 rows x 9 cols")]
    S3 --> FIN[("data/final/online_retail.csv<br/>805,531 rows x 6 cols")]
    FIN --> NB["Cohort & Retention Analytics<br/>(Jupyter Notebooks)"]
```

1. **Stage 01 — Data Ingestion** ([`src/rca/core/pipelines/stage_01_data_ingestion.py`](./src/rca/core/pipelines/stage_01_data_ingestion.py), [`src/rca/core/components/data_ingestion.py`](./src/rca/core/components/data_ingestion.py))
   - Streams `online+retail+ii.zip` over HTTPS via `httpx` (cached when already downloaded), extracts `online_retail_II.xlsx`, and exports each yearly worksheet (`Year 2009-2010`, `Year 2010-2011`) to `data/interim/*.csv`.
2. **Stage 02 — Data Validation** ([`src/rca/core/pipelines/stage_02_data_validation.py`](./src/rca/core/pipelines/stage_02_data_validation.py), [`src/rca/core/components/data_validation.py`](./src/rca/core/components/data_validation.py))
   - Validates every interim CSV against [`config/schema.yaml`](./config/schema.yaml) for non-empty row counts, exact column names, and compatible pandas data types.
3. **Stage 03 — Data Preprocessing** ([`src/rca/core/pipelines/stage_03_data_preprocessor.py`](./src/rca/core/pipelines/stage_03_data_preprocessor.py), [`src/rca/core/components/data_preprocessor.py`](./src/rca/core/components/data_preprocessor.py))
   - Concatenates interim sheets, drops unattributed guest rows (`Customer ID` null) and cancelled/adjustment invoices (`C*`, `A*`), splits `InvoiceDate` into date and time, standardizes column names and dtypes (`data/processed/online_retail_data.csv`), and derives positive-revenue transactions (`sales_amount > 0`) in `data/final/online_retail.csv`.

For complete dataset lineage, directory layout, and column-by-column definitions across all three stages, see **[`data/README.md`](./data/README.md)** and **[`data/DICTIONARY.md`](./data/DICTIONARY.md)**.

---

## Key Analytical Highlights

- **Data Quality & Geographic Concentration** ([`notebooks/01_data_ingestion_analysis.ipynb`](./notebooks/01_data_ingestion_analysis.ipynb)):
  - `75.5%` (`805,531` of `1,067,371`) of raw line items map to attributed, non-cancelled positive-revenue purchases across **`5,878` unique customers** and **`17.74M` GBP** in sales (`22.8%` of raw rows are guest checkouts lacking a `Customer ID`, and `1.8%` are `'C*'` cancellations).
  - The **United Kingdom** drives **`83.0%` (`14.72M` GBP)** of attributed revenue, followed by wholesale buyers in Ireland (`EIRE`, `3.5%`), the Netherlands (`3.1%`), Germany (`2.4%`), and France (`2.0%`).
- **Cohort Retention, Seasonality & Right-Censoring** ([`notebooks/02_customer_analysis.ipynb`](./notebooks/02_customer_analysis.ipynb)):
  - Across the Year-1 study window (`4,342` customers, `9.40M` GBP), **`18%–26%` of newly acquired 2010 cohorts reorder in Month 1** (`35%` for the initial `2009-12` cohort).
  - Because buyers are predominantly giftware wholesalers, dormant accounts **reactivate strongly in Q4**: `50%` of the `2009-12` cohort placed orders in November 2010 (`40%` maturity-adjusted retention at Month 11).
  - Accounting for cohort maturity (excluding unelapsed future `NaN` months from the denominator) shows **true 12-month retention holds at `38%`**, overturning the apparent `8%` drop seen in unadjusted total-base curves.

---

## Repository Structure

### Current Layout

```text
retail-customer-analysis/
├── .agents/skills/                        # Workspace AI agent skills (commit, lint, notebook refactor)
├── config/
│   ├── configs.yaml                       # Pipeline URLs, flags, and stage file paths
│   └── schema.yaml                        # Expected interim CSV columns and dtypes
├── data/
│   ├── README.md                          # Dataset provenance, ASCII tree, and pipeline lineage
│   └── DICTIONARY.md                      # Raw, processed, and final column schemas & rules
├── docs/
│   └── folder-structure.md                # Detailed target architecture & directory guide
├── notebooks/
│   ├── 01_data_ingestion_analysis.ipynb   # Workbook inspection, EDA quality audit & cleaning
│   └── 02_customer_analysis.ipynb         # Monthly cohort retention, churn & maturity analysis
├── reports/                               # Generated analytical exports / reports
├── src/                                   # Packaging container (NO __init__.py)
│   └── rca/                               # Installable Python package (`from rca...`)
│       ├── shared/
│       │   ├── config.py                  # YAML Box configuration loader
│       │   ├── constants.py               # Project root, config, and schema Path constants
│       │   ├── exceptions.py              # AppException and traceback utilities
│       │   ├── helpers.py                 # Directory creation and ZIP archive helpers
│       │   └── logger.py                  # Timezone-aware Loguru + Rich console/file logger
│       └── core/
│           ├── components/
│           │   ├── data_ingestion.py      # Stage 01 download, unzip, and Excel-to-CSV export
│           │   ├── data_validation.py     # Stage 02 schema and dtype verification
│           │   └── data_preprocessor.py   # Stage 03 cleaning and feature derivation
│           └── pipelines/
│               ├── runner.py              # Sequential 3-stage ETL entrypoint (`rca-etl`)
│               ├── stage_01_data_ingestion.py
│               ├── stage_02_data_validation.py
│               └── stage_03_data_preprocessor.py
├── tests/
│   ├── conftest.py
│   ├── unit/                              # Shared utilities, validation, and stage runner tests
│   └── integration/                       # End-to-end 3-stage ETL pipeline tests
├── justfile                               # Task runner recipes (run, lint, format, test, clear-logs)
├── pyproject.toml                         # Package build (`uv_build`), `rca-etl` script, Ruff & Pytest
└── uv.lock                                # Deterministic dependency lockfile
```

### Target Platform Layout (Planned Roadmap)

As the project expands to include a **FastAPI** backend, **Typer + Rich** CLI, **Textual** TUI, **AI Agents**, **Next.js + OpenUI** frontend/chatbot, and **Power BI** dashboards, the repository follows the reference blueprint below (adopting layers progressively as needed). See **[`docs/folder-structure.md`](./docs/folder-structure.md)** for a full breakdown of every directory's role, `application/` & `infrastructure/` patterns, dependency rules, and progressive adoption stages.

```text
retail-customer-analysis/
├── .agents/skills/                        # Workspace AI coding-agent skills
├── .github/                               # GitHub Actions CI/CD (ci-python.yml, ci-ui.yml, dependabot.yml)
├── config/                                # Non-secret declarative configs (configs.yaml, schema.yaml, agents.yaml)
├── docs/                                  # Architecture guides, ADRs & folder-structure.md
├── src/                                   # Packaging root (NO __init__.py)
│   └── rca/                               # Root Python package (`from rca...`)
│       ├── shared/                        # Cross-cutting (config.py, helpers.py, logger.py, exceptions.py, constants.py)
│       ├── core/                          # Pure domain logic (components/, pipelines/, analytics/)
│       ├── application/                   # Use-case coordination (ports/, schemas/, services/)
│       ├── infrastructure/                # External adapters (storage/, persistence/, llm/, cache/)
│       ├── agents/                        # AI orchestration (prompts/, tools/, workflows/, memory/, guardrails/)
│       ├── api/                           # FastAPI backend (app.py, dependencies.py, middleware.py, schemas/, routers/)
│       ├── cli/                           # Typer + Rich CLI (`rca ...` — app.py, formatters.py, commands/)
│       └── tui/                           # Textual + Rich TUI (`rca tui` — app.py, screens/, widgets/, styles/, services/)
├── ui/                                    # Next.js frontend + OpenUI chatbot (src/app/, components/, lib/)
├── bi/
│   └── powerbi/                           # Version-controlled Power BI Project (.pbip, .Report/, .SemanticModel/)
├── data/                                  # Local dev data workspace (external/, raw/, interim/, processed/, final/)
├── notebooks/                             # Numbered research & EDA notebooks
├── reports/                               # Generated static outputs (figures/, exports/)
├── tests/                                 # Automated tests (unit/, integration/, e2e/)
├── deploy/                                # Container configs (Dockerfile.api, Dockerfile.ui, docker-compose.yml)
├── logs/                                  # Git-ignored runtime logs
├── .env                                   # Git-ignored local secrets & environment overrides
├── .env.example                           # Committed template of required environment variables
├── justfile                               # Unified task runner (`just api`, `just ui`, `just test`)
├── pyproject.toml                         # Single Python config + `[project.scripts]` (`rca = "rca.cli.app:app"`)
└── README.md
```

---

## Quickstart

### Prerequisites
- **[`uv`](https://docs.astral.sh/uv/)** (`>= 0.10`) — manages Python `3.13`, `.venv`, dependencies, and `just`.

### 1. Install Dependencies & Git Hooks

```powershell
# Create .venv and install runtime + dev dependencies from uv.lock
uv sync

# Install automatic pre-commit git hooks
uv run just pre-commit-install
```

### 2. Run the ETL Pipeline

```powershell
uv run just run
# or directly via the installed script:
uv run rca-etl
```

This downloads the UCI dataset (if not already cached in `data/external/`), extracts and validates the interim CSVs, and generates `data/processed/online_retail_data.csv` and `data/final/online_retail.csv`. Structured logs are written to both the terminal and `logs/<YYYY_MM_DD_HH_mm_ss>.log`.

### 3. Developer Commands (`justfile`)

Run `uv run just` (or `just` with `.venv` activated) to list all recipes:

| Command | Description |
| :--- | :--- |
| `uv run just run` | Execute the full 3-stage ETL pipeline (`rca-etl`) |
| `uv run just check` | Run Ruff linter followed by Ruff formatter |
| `uv run just lint` / `lint-fix` | Check (or auto-fix) lint rules across Python files and notebooks |
| `uv run just format` | Format Python modules and Jupyter notebooks with Ruff |
| `uv run just test` | Run the `pytest` unit and pipeline integration suite |
| `uv run just pre-commit` | Run all `pre-commit` hooks across every tracked file |
| `uv run just clear-logs` | Delete generated `.log` files inside `logs/` |

---

## Tech Stack

- **Language & Packaging:** Python `3.13`, `uv` (`pyproject.toml` + `uv.lock`)
- **Data & Ingestion:** `pandas` (`3.1`), `pyarrow`, `numpy`, `openpyxl`, `httpx`, `pyyaml`, `python-box`
- **Visualization:** `matplotlib`, `seaborn`
- **Observability:** `loguru`, `rich`, `pendulum`
- **Quality & Task Automation:** `ruff`, `pytest`, `pre-commit`, `rust-just`
