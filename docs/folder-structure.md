# Target Repository Architecture & Folder Structure

This document defines the scalable, production-grade folder architecture for **Retail Customer Analysis (`rca`)** as the repository evolves from a standalone Python ETL & notebook project into a full-stack analytics platform featuring:

- **Core ETL & Customer Analytics Engine** (`pandas`, `pyarrow`)
- **AI Agents Layer** (LLM workflows, tool-calling over core analytics)
- **FastAPI Backend** (REST + SSE streaming endpoints)
- **Typer + Rich CLI** (`rca` terminal application)
- **Next.js Frontend + OpenUI Chatbot** (web dashboards & generative-UI copilot)
- **Power BI Analytics** (version-controlled `.pbip` reports & TMDL semantic models)

---

## 1. Complete Target Directory Tree

```text
retail-customer-analysis/
├── .agents/skills/                        # Workspace AI coding-agent skills
│
├── .github/                               # GitHub Actions CI/CD & repo automation
│   ├── workflows/
│   │   ├── ci-python.yml                  # Path-filtered Ruff + Pytest checks (uv)
│   │   ├── ci-ui.yml                      # Path-filtered Next.js lint, typecheck & build
│   │   └── cd-release.yml                 # Container builds & deployment on main / tags
│   ├── PULL_REQUEST_TEMPLATE.md           # PR review & verification checklist
│   └── dependabot.yml                     # Automated updates for uv, npm & Actions
│
├── config/                                # Declarative configs (renamed from conf/)
│   ├── configs.yaml                       # Pipeline URLs, flags, and storage paths
│   ├── schema.yaml                        # Data validation column & dtype contracts
│   └── agents.yaml                        # LLM model names, temperatures & tool settings
│
├── docs/                                  # Architecture decisions, guides & specs
│   └── folder-structure.md                # Detailed directory & layer reference (this file)
│
├── src/                                   # Python packaging root (NO __init__.py here)
│   └── rca/                               # Root Python namespace (`from rca...`)
│       ├── __init__.py
│       │
│       ├── shared/                        # Cross-cutting modules (zero framework deps)
│       │   ├── __init__.py
│       │   ├── config.py                  # read_yaml() + Pydantic Settings (.env + YAML)
│       │   ├── helpers.py                 # create_directories(), unzip_file(), shared helpers
│       │   ├── logger.py                  # Timezone-aware Loguru + Rich logger setup
│       │   ├── exceptions.py              # AppException hierarchy & error formatting
│       │   └── constants.py               # Repository root paths & global constants
│       │
│       ├── core/                          # Pure domain logic, ETL pipelines & analytics
│       │   ├── __init__.py
│       │   ├── io.py                      # Parquet/CSV/Excel dataset readers & writers
│       │   ├── components/                # Data ingestion, validation & preprocessing steps
│       │   ├── pipelines/                 # Stage 01, 02, 03 pipeline orchestrators
│       │   └── analytics/                 # Productionized notebook logic (rfm.py, cohorts.py, kpis.py)
│       │
│       ├── agents/                        # AI Agent orchestration layer
│       │   ├── __init__.py
│       │   ├── prompts/                   # System & task prompt templates
│       │   ├── tools/                     # Typed tool wrappers calling rca.core.analytics
│       │   └── workflows/                 # Agent graphs, conversation memory & runners
│       │
│       ├── api/                           # FastAPI backend (HTTP / SSE delivery layer)
│       │   ├── __init__.py
│       │   ├── app.py                     # FastAPI app factory & lifespan hooks
│       │   ├── dependencies.py            # Auth, settings & service injection
│       │   ├── middleware.py              # CORS, request tracing & global error handlers
│       │   ├── schemas/                   # Pydantic HTTP request/response contracts
│       │   └── routers/
│       │       ├── health.py              # Liveness & readiness probes
│       │       ├── pipelines.py           # Trigger & inspect ETL pipeline runs
│       │       ├── analytics.py           # Cohort, RFM & KPI endpoints for dashboards
│       │       └── chat.py                # Streaming endpoint powering the OpenUI chatbot
│       │
│       └── cli/                           # Typer + Rich terminal app (`rca ...`)
│           ├── __init__.py
│           ├── app.py                     # Root Typer app bound via [project.scripts]
│           ├── formatters.py              # Rich tables, panels, trees & spinners
│           └── commands/
│               ├── pipeline.py            # e.g., `rca pipeline run`
│               ├── analyze.py             # e.g., `rca analyze cohorts`
│               └── chat.py                # e.g., `rca chat` (interactive terminal agent)
│
├── ui/                                    # Next.js frontend (Node / TypeScript runtime)
│   ├── src/
│   │   ├── app/
│   │   │   ├── (dashboard)/               # Interactive customer analytics pages
│   │   │   └── chat/                      # OpenUI generative-UI chatbot route/copilot
│   │   ├── components/                    # Shared UI + registered OpenUI components
│   │   └── lib/                           # Typed FastAPI HTTP/SSE client
│   ├── package.json
│   └── tsconfig.json
│
├── bi/                                    # Authored Business Intelligence assets
│   └── powerbi/
│       ├── retail_analytics.pbip          # Git-friendly Power BI Project file (prefer over .pbix)
│       ├── retail_analytics.Report/       # Report pages & visual definitions (JSON)
│       ├── retail_analytics.SemanticModel/# TMDL star-schema tables, relationships & DAX
│       ├── themes/                        # Custom JSON brand color/typography themes
│       └── README.md                      # Local data-source parameter & refresh guide
│
├── data/                                  # Git-ignored local data lakehouse layers
│   ├── external/                          # Downloaded upstream archives (.zip)
│   ├── raw/                               # Extracted unmodified source workbooks (.xlsx)
│   ├── interim/                           # Sheet-level standardized extracts (.csv)
│   ├── processed/                         # Cleaned, typed transaction records
│   ├── final/                             # Analytics-ready tables (feeds API & Power BI)
│   ├── DICTIONARY.md                      # Column-level schemas & business rules
│   └── README.md                          # Dataset provenance & stage lineage
│
├── notebooks/                             # Numbered research & EDA notebooks (01_..., 02_...)
│
├── reports/                               # Generated static outputs (NOT authored BI code)
│   ├── figures/                           # Exported PNG/SVG charts from notebooks/CLI
│   └── exports/                           # Generated HTML/PDF/Markdown summaries
│
├── tests/                                 # Automated test suite mirroring src/rca/
│   ├── conftest.py                        # Shared fixtures & temporary datasets
│   ├── unit/                              # Fast isolated tests (shared/, core/, agents/)
│   └── integration/                       # End-to-end tests (api/ TestClient, cli/ CliRunner, pipelines/)
│
├── deploy/                                # Container & deployment manifests
│   ├── Dockerfile.api
│   ├── Dockerfile.ui
│   └── docker-compose.yml
│
├── logs/                                  # Git-ignored runtime log files
├── justfile                               # Unified task runner (`just api`, `just ui`, `just test`)
├── pyproject.toml                         # Python metadata, deps & `[project.scripts]` (`rca = "rca.cli.app:app"`)
├── uv.lock                                # Deterministic Python lockfile
└── README.md                              # Project overview & quickstart
```

---

## 2. Core Architectural Decisions

### 2.1 Separating Runtimes at the Root vs. Unifying Python in `src/rca/`
- **Separate runtimes sit at the root:** Python (`src/`), Node/TypeScript (`ui/`), and Power BI (`bi/`) have completely separate toolchains and build artifacts, so they live as distinct top-level directories.
- **Why `src/rca/` instead of flat folders (`api/`, `cli/`, `agents/`) at root or directly under `src/`:**
  1. **Installable CLI Packaging:** `src/` has **no** `__init__.py`. When `uv sync` runs, `src/` acts as an invisible build container and installs `rca` cleanly into `.venv/Lib/site-packages/rca/`, enabling `[project.scripts]` commands like `rca pipeline run`.
  2. **Zero PyPI Import Collisions:** Generic names like `agents`, `api`, `cli`, or `core` collide with third-party libraries (for example, OpenAI's Agents SDK is imported as `import agents`). Namespacing under `rca` (`from rca.agents...`) prevents shadowing bugs.
  3. **No `sys.path` Hacks in Notebooks or Tests:** Because `rca` is installed in editable mode inside `.venv`, `from rca.core.analytics import ...` works out-of-the-box from `notebooks/`, `tests/`, FastAPI, and CLI commands without `sys.path.append("..")`.

### 2.2 Declarative `config/` at Root vs. Typed Loader in `rca/shared/config.py`
- **`config/` (repo root):** Holds human-editable YAML configuration files (`configs.yaml`, `schema.yaml`, `agents.yaml`). Keeping declarative configs at the root makes Docker volume mounts, CI overrides, and notebook inspection straightforward without digging into Python source folders.
- **`src/rca/shared/config.py`:** Holds the Python configuration *loader* (`read_yaml()` combined with `pydantic-settings` for `.env` secrets and API keys) so all Python layers consume validated, typed settings objects.

### 2.3 Why There Is No `utils/` Folder ("Name by Topic, Scope by Layer")
Generic `utils/` directories turn into high-coupling dumping grounds as a codebase grows—causing duplicate helpers, circular imports, and slow CLI startup times (e.g., importing a tiny string helper accidentally dragging in `pandas` or `fastapi`).

Instead, every helper function is **named by topic** and **placed in the narrowest layer that owns its dependencies**:

| Helper Dependency Profile | Target Location | Example Topic Modules |
| :--- | :--- | :--- |
| **Pure Python / stdlib / YAML** (used across 2+ layers) | `src/rca/shared/` | `helpers.py` (directories, zip, general helpers), `dates.py` (`pendulum`), `strings.py`, `decorators.py` |
| **Pandas / NumPy / PyArrow** | `src/rca/core/` | `io.py` (Parquet/CSV/Excel I/O), `dataframe.py` (dtype optimization, column cleaning) |
| **FastAPI / HTTP / Auth** | `src/rca/api/` | `dependencies.py`, `pagination.py`, `security.py` |
| **Typer / Rich Terminal UI** | `src/rca/cli/` | `formatters.py` (Rich tables, progress spinners), `prompts.py` |
| **LLM Prompts / Tokens / Tool Parsing** | `src/rca/agents/` | `parsers.py`, `token_counter.py` |

*Pragmatic Rule of 3:* Tiny pure-Python one-liners without an obvious topic file yet may temporarily live in `rca/shared/helpers.py`; once 3+ functions share a theme, extract them into a dedicated topic module (e.g., `rca/shared/dates.py`).

---

## 3. Directory-by-Directory Responsibilities

### Python Package Layers (`src/rca/`)

- **`src/rca/shared/` — Cross-Cutting Foundation**
  - Houses `logger.py`, `exceptions.py`, `constants.py`, `config.py`, and `helpers.py` (migrated from `src/utils/basic_utils.py`).
  - **Strict invariant:** Must never import from `core`, `agents`, `api`, or `cli`, nor depend on web/CLI frameworks (`fastapi`, `typer`).
- **`src/rca/core/` — Domain, ETL & Analytics Engine**
  - Pure business logic completely agnostic to how it is invoked (HTTP request, CLI command, AI agent tool, or Jupyter notebook).
  - `components/` & `pipelines/`: Deterministic ETL stages (ingestion, schema validation, preprocessing).
  - `analytics/`: Reusable functions & classes promoted out of `notebooks/` (cohort retention matrices, maturity-adjusted churn, RFM segmentation, wholesale seasonality KPIs).
  - `io.py`: Centralized reading/writing of `data/` artifacts (CSV, Parquet, Excel).
- **`src/rca/agents/` — AI Orchestration**
  - Wraps `rca.core` capabilities as structured tools (`tools/`), manages versioned prompt templates (`prompts/`), and coordinates multi-step reasoning or conversational state (`workflows/`).
  - Shared by both the FastAPI chat router (`api/routers/chat.py`) and the interactive CLI (`cli/commands/chat.py`).
- **`src/rca/api/` — FastAPI Delivery Layer**
  - Thin HTTP/SSE adapter: validates incoming requests via `schemas/`, delegates execution to `core/` or `agents/`, and serializes responses.
  - `routers/chat.py` exposes the streaming endpoint consumed by the OpenUI chatbot in `ui/`.
  - Contains **zero** Pandas transformation or domain math logic.
- **`src/rca/cli/` — Typer + Rich Delivery Layer**
  - Thin terminal adapter: parses CLI flags/arguments via Typer (`commands/`), calls `core/` or `agents/`, and renders human-friendly Rich tables, trees, and progress bars (`formatters.py`).

### Non-Python Consumption & Asset Folders

- **`ui/` — Next.js Frontend & OpenUI Chatbot**
  - Standalone TypeScript/React application using Next.js App Router.
  - Houses both traditional analytical dashboards (`app/(dashboard)/`) and the conversational generative-UI experience (`app/chat/`) built with OpenUI, sharing authentication, layout, and API clients (`lib/`) that talk exclusively to FastAPI (`rca/api`).
- **`bi/powerbi/` — Authored Business Intelligence**
  - Dedicated home for authored BI code, separated from `reports/` (which stores ephemeral, script-generated exports).
  - Uses Power BI Project format (`.pbip` + `.Report/` + `.SemanticModel/` with TMDL) so DAX measures, relationships, and visual layouts remain plain-text and Git-diffable. (If binary `.pbix` files are ever used, track `*.pbix` with Git LFS.)
  - Connects strictly to `data/final/` via a Power BI folder-path parameter so datasets act as a clean contract between Python ETL and Power BI.
- **`data/` — Local Data Lakehouse**
  - Multi-stage storage (`external/` → `raw/` → `interim/` → `processed/` → `final/`). Data files remain git-ignored while `README.md` and `DICTIONARY.md` document schemas and lineage.
- **`notebooks/` — Research & Prototyping Sandbox**
  - Numbered Jupyter notebooks (`01_...`, `02_...`) for exploratory analysis and prototyping. Once analytical logic stabilizes and needs to serve the API, CLI, or Agents, refactor it into `src/rca/core/analytics/` and import it back into the notebook.
- **`reports/` — Generated Static Artifacts**
  - Machine-generated outputs produced by notebooks, CLI commands, or pipelines (`figures/*.png`, `exports/*.html`, `.pdf`, `.md`). Safe to clean and regenerate.
- **`docs/` — Project Documentation**
  - Living engineering documentation: architecture guides, API contracts, agent design docs, and ADRs (Architecture Decision Records).
- **`tests/` — Automated Verification**
  - Split into fast `tests/unit/` (isolated logic in `shared`, `core`, `agents`) and `tests/integration/` (FastAPI `TestClient`, Typer `CliRunner`, and end-to-end ETL stage tests).
- **`.github/` — CI/CD & Repository Automation**
  - Houses path-filtered GitHub Actions workflows (`ci-python.yml` for `uv`/`ruff`/`pytest`, `ci-ui.yml` for Next.js lint/typecheck/build, and `cd-release.yml` for container deployments) alongside `dependabot.yml` and PR templates.
- **`deploy/` — Infrastructure & Containers**
  - Keeps Dockerfiles and `docker-compose.yml` organized in one place once `api` and `ui` are containerized.

---

## 4. Dependency Direction (The Golden Rule)

All imports and service calls follow a strict **one-way inward dependency graph**:

```mermaid
flowchart TD
    UI["ui/ (Next.js + OpenUI)"] -- "HTTP / SSE" --> API["rca.api (FastAPI)"]
    PBI["bi/powerbi/ (.pbip)"] -- "Reads Parquet/CSV" --> DATA[("data/final/")]
    CLI["rca.cli (Typer + Rich)"] --> AGENTS["rca.agents"]
    CLI --> CORE["rca.core (ETL & Analytics)"]
    API --> AGENTS
    API --> CORE
    AGENTS -- "Tool Calls" --> CORE
    CORE -- "Writes" --> DATA
    API -.-> SHARED["rca.shared (config, helpers, logger, exceptions)"]
    CLI -.-> SHARED
    AGENTS -.-> SHARED
    CORE -.-> SHARED
```

1. **`ui/`** communicates with Python exclusively over HTTP/SSE via **`rca.api`**.
2. **`rca.api`** and **`rca.cli`** are peer delivery layers—they never import each other.
3. **`rca.agents`** orchestrates LLM workflows by calling tools backed by **`rca.core`**.
4. **`rca.core`** never imports from `api`, `cli`, or `agents`.
5. **`rca.shared`** sits at the bottom and never imports from any upper layer.

---

## 5. Phase 1 Migration Map (Completed)

Phase 1 migrated the initial repository layout into the `src/rca/` and `config/` foundation as follows:

| Previous Path | Current Path | Notes |
| :--- | :--- | :--- |
| `conf/configs.yaml` | `config/configs.yaml` | Renamed `conf/` → `config/` |
| `conf/schema.yaml` | `config/schema.yaml` | Anchored via `PROJECT_ROOT` in `constants.py` |
| `src/constants.py` | `src/rca/shared/constants.py` | Exposes `PROJECT_ROOT`, `CONFIGS`, and `SCHEMA` |
| `src/exceptions.py` | `src/rca/shared/exceptions.py` | Unchanged behavior, `rca.shared` import |
| `src/logger.py` | `src/rca/shared/logger.py` | Unchanged behavior, `rca.shared` import |
| `src/utils/basic_utils.py` (`read_yaml`) | `src/rca/shared/config.py` | Ready to pair with `pydantic-settings` |
| `src/utils/basic_utils.py` (`create_directories`, `unzip_file`) | `src/rca/shared/helpers.py` | Removed `src/utils/` folder |
| `src/components/*.py` | `src/rca/core/components/*.py` | Pure ETL step implementations |
| `src/pipelines/*.py` | `src/rca/core/pipelines/*.py` | Stage 01–03 orchestrators |
| `main.py` | `src/rca/core/pipelines/runner.py` | Exposed as `rca-etl` until Typer `rca` CLI is added |
