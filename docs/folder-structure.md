# Target Repository Architecture & Reference Folder Structure

This document defines the scalable, production-grade reference architecture for **Retail Customer Analysis (`rca`)**—and serves as a reusable blueprint for future multi-capability Python, AI, Web, and BI platforms.

Not every directory below needs to exist on Day 1. Folders should be introduced **progressively as capabilities are built**, while following the boundaries and dependency rules documented here from the start:

- **Core Domain, ETL & Analytics Engine** (`pandas`, `pyarrow`, pure business rules)
- **Application Layer** (multi-step use-case orchestration & port interfaces)
- **Infrastructure Layer** (storage backends, databases, caches & LLM provider SDKs)
- **AI Agents Layer** (prompts, tools, workflows, memory & guardrails)
- **FastAPI Backend** (REST + SSE streaming endpoints)
- **Typer + Rich CLI** (`rca` scriptable command-line interface)
- **Textual + Rich TUI** (`rca tui` interactive terminal application)
- **Next.js Frontend + OpenUI Chatbot** (web dashboards & generative-UI copilot)
- **Power BI Analytics** (version-controlled `.pbip` reports & TMDL semantic models)

---

## 1. Complete Reference Directory Tree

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
├── config/                                # Non-secret declarative defaults (YAML)
│   ├── configs.yaml                       # Pipeline URLs, flags & default relative paths
│   ├── schema.yaml                        # Data validation column & dtype contracts
│   └── agents.yaml                        # Default model names, temperatures & tool configs
│
├── docs/                                  # Living engineering documentation
│   ├── architecture/                      # System diagrams, API & data flow specs
│   ├── adr/                               # Architecture Decision Records (0001-..., etc.)
│   └── folder-structure.md                # Reference directory & layer blueprint (this file)
│
├── src/                                   # Python packaging root (NO __init__.py here)
│   └── rca/                               # Root Python namespace (`from rca...`)
│       ├── __init__.py
│       │
│       ├── shared/                        # Cross-cutting foundation (zero framework deps)
│       │   ├── __init__.py
│       │   ├── config.py                  # read_yaml() + Pydantic Settings (.env + YAML)
│       │   ├── helpers.py                 # create_directories(), unzip_file(), pure helpers
│       │   ├── logger.py                  # Timezone-aware Loguru + Rich logger setup
│       │   ├── exceptions.py              # AppException hierarchy & error formatting
│       │   └── constants.py               # PROJECT_ROOT & env-overridable path defaults
│       │
│       ├── core/                          # Pure domain logic, ETL transformations & analytics
│       │   ├── __init__.py
│       │   ├── components/                # Data ingestion, validation & preprocessing logic
│       │   ├── pipelines/                 # Stage 01, 02, 03 ETL orchestrators & runner
│       │   └── analytics/                 # Productionized notebook logic (rfm.py, cohorts.py, kpis.py)
│       │
│       ├── application/                   # Use-case coordination ("What the app does")
│       │   ├── __init__.py
│       │   ├── ports/                     # Protocol interfaces (repositories, storage, LLM)
│       │   ├── schemas/                   # Transport-agnostic DTOs / command & result models
│       │   └── services/                  # Shared orchestration (pipeline, analytics, chat services)
│       │
│       ├── infrastructure/                # External integrations ("How the app talks to systems")
│       │   ├── __init__.py
│       │   ├── storage/                   # Local filesystem, Parquet/CSV/Excel, S3 / Azure Blob
│       │   ├── persistence/               # PostgreSQL, DuckDB, or SQLite repositories
│       │   ├── llm/                       # OpenAI / Anthropic / Gemini client adapters & factories
│       │   └── cache/                     # Redis or disk-backed caching adapters
│       │
│       ├── agents/                        # AI Agent orchestration layer
│       │   ├── __init__.py
│       │   ├── prompts/                   # Versioned system & task prompt templates
│       │   ├── tools/                     # Typed tool wrappers calling core / application
│       │   ├── workflows/                 # Agent graphs, multi-step state & runners
│       │   ├── memory/                    # Short-term session & long-term retrieval memory
│       │   └── guardrails/                # Input/output validation & safety filters
│       │
│       ├── api/                           # FastAPI backend (HTTP / SSE delivery adapter)
│       │   ├── __init__.py
│       │   ├── app.py                     # FastAPI app factory & lifespan hooks
│       │   ├── dependencies.py            # Auth, settings & service/infra dependency injection
│       │   ├── middleware.py              # CORS, request tracing & global error handlers
│       │   ├── schemas/                   # HTTP-specific Pydantic request/response contracts
│       │   └── routers/
│       │       ├── health.py              # Liveness & readiness probes
│       │       ├── pipelines.py           # Trigger & inspect ETL pipeline runs
│       │       ├── analytics.py           # Cohort, RFM & KPI endpoints for dashboards
│       │       └── chat.py                # Streaming endpoint powering the OpenUI chatbot
│       │
│       ├── cli/                           # Typer + Rich CLI (`rca ...` — scriptable commands)
│       │   ├── __init__.py
│       │   ├── app.py                     # Root Typer app bound via [project.scripts]
│       │   ├── formatters.py              # Rich tables, panels, trees & progress spinners
│       │   └── commands/
│       │       ├── pipeline.py            # e.g., `rca pipeline run --stage all`
│       │       ├── analyze.py             # e.g., `rca analyze cohorts`
│       │       └── chat.py                # e.g., `rca chat --query "..."` (one-shot prompt)
│       │
│       └── tui/                           # Textual + Rich TUI (`rca tui` — interactive terminal UI)
│           ├── __init__.py
│           ├── app.py                     # Textual App entrypoint (`run_tui()`)
│           ├── screens/                   # Full-screen views (dashboard, chatbot, pipelines, analytics)
│           ├── widgets/                   # Reusable Textual components (tables, chat stream, status)
│           ├── styles/                    # Textual CSS stylesheets (`app.tcss`)
│           └── services/                  # UI-state & async streaming adapters (no domain logic)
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
│       └── README.md                      # Data-source parameter & refresh guide
│
├── data/                                  # Git-ignored local development data workspace
│   ├── external/                          # Downloaded upstream archives (.zip)
│   ├── raw/                               # Extracted unmodified source workbooks (.xlsx)
│   ├── interim/                           # Sheet-level standardized extracts (.csv)
│   ├── processed/                         # Cleaned, typed transaction records
│   ├── final/                             # Analytics-ready tables (local contract for API & BI)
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
│   ├── unit/                              # Fast isolated tests (shared/, core/, application/, agents/)
│   ├── integration/                       # Adapter tests (api/ TestClient, cli/ CliRunner, storage/)
│   └── e2e/                               # Full system / workflow smoke tests
│
├── deploy/                                # Container & deployment manifests
│   ├── Dockerfile.api
│   ├── Dockerfile.ui
│   └── docker-compose.yml
│
├── logs/                                  # Git-ignored runtime log files
├── .env                                   # Git-ignored local secrets & environment overrides
├── .env.example                           # Committed template documenting required env vars
├── .gitignore
├── justfile                               # Unified task runner (`just api`, `just ui`, `just test`)
├── pyproject.toml                         # Python metadata, deps & `[project.scripts]` (`rca = "rca.cli.app:app"`)
├── uv.lock                                # Deterministic Python lockfile
└── README.md                              # Project overview & quickstart
```

---

## 2. Core Architectural Principles

### 2.1 Organize by Runtime First, Interface Type Second
- **Separate technology runtimes live at the repository root:** Python (`src/`), Node/TypeScript (`ui/`), and Power BI (`bi/`) have independent toolchains, dependencies, and build lifecycles.
- **Keep all Python interfaces unified inside `src/rca/`:** Even though `api/` (FastAPI), `cli/` (Typer), and `tui/` (Textual) are user/client interfaces, they share the Python runtime, `.venv`, `pyproject.toml`, and internal domain packages:
  1. **Installable Packaging:** `src/` has **no** `__init__.py`. `uv sync` installs `rca` cleanly into `.venv/Lib/site-packages/rca/`, powering `[project.scripts]` commands (`rca ...`).
  2. **Zero PyPI Collisions:** Namespacing under `rca` (`from rca.agents...`, `from rca.cli...`) prevents shadowing third-party packages like `agents` or `cli`.
  3. **Zero `sys.path` Hacks:** Editable installation makes `from rca...` work identically from `notebooks/`, `tests/`, Docker containers, CLI, and TUI.

*(Only extract a Python component like `tui/` to the repo root if it becomes an independently versioned and distributed product with conflicting dependencies—and even then, prefer `uv` workspaces under `packages/`.)*

### 2.2 Three-Tier Configuration & Secret Strategy (`config/` + `.env` + `shared/config.py`)
Configuration is strictly separated into three concerns:
1. **Non-Secret Application Defaults (`config/*.yaml`):** Committed YAML files (`configs.yaml`, `schema.yaml`, `agents.yaml`) holding pipeline structure, validation schemas, and default model parameters. Never store credentials or API keys in YAML.
2. **Environment Overrides & Secrets (`.env` & `.env.example`):**
   - `.env.example` is **committed** to document every supported variable (`RCA_CONFIG_DIR`, `RCA_DATA_DIR`, `DATABASE_URL`, `OPENAI_API_KEY`) with safe placeholder values.
   - `.env` is **git-ignored** for local developer secrets; in CI/Docker/cloud, real environment variables or secret managers are injected directly.
3. **Validated Settings Loader (`src/rca/shared/config.py`):** Combines `read_yaml()` with `pydantic-settings` and `PROJECT_ROOT` defaults (`src/rca/shared/constants.py`) so paths never depend on the shell's current working directory (`Path.cwd()`).

### 2.3 Treating `data/` as a Development Workspace, Not Hardcoded Prod Storage
Local `data/{external,raw,interim,processed,final}/` folders are ideal for local ETL and notebook exploration, but assuming a local Git folder breaks once FastAPI runs inside Docker, ETL runs in CI, and Power BI runs on another machine.
- **Local Dev:** Defaults to `PROJECT_ROOT / "data"` (overridable via `RCA_DATA_DIR`).
- **Docker:** Bind-mounted or named volumes mapped to `RCA_DATA_DIR`.
- **Production & Shared BI:** Backed by `src/rca/infrastructure/storage/` and `persistence/` (S3 / Azure Blob / DuckDB / PostgreSQL), giving Power BI and FastAPI a stable, shared data contract.

### 2.4 Why There Is No `utils/` Folder ("Name by Topic, Scope by Layer")
Generic `utils/` folders become high-coupling dumping grounds—causing duplicate functions, circular imports, and slow CLI startup times (e.g., importing a string helper accidentally importing `pandas`, `fastapi`, or `textual`).

Every helper is **named by topic** and **placed in the narrowest layer that owns its dependencies**:

| Helper Dependency Profile | Target Location | Example Topic Modules |
| :--- | :--- | :--- |
| **Pure Python / stdlib / YAML** (used across 2+ layers) | `src/rca/shared/` | `helpers.py` (directories, zip, small generic helpers), `dates.py` (`pendulum`), `strings.py`, `decorators.py` |
| **Pandas / NumPy / PyArrow** (pure data transforms) | `src/rca/core/` | `dataframe.py` (dtype downcasting, column normalization) |
| **Storage / DB / Cloud / LLM SDKs** | `src/rca/infrastructure/` | `storage/parquet.py`, `persistence/postgres.py`, `llm/client.py` |
| **FastAPI / HTTP / Auth** | `src/rca/api/` | `dependencies.py`, `pagination.py`, `security.py` |
| **Typer / Rich CLI Output** | `src/rca/cli/` | `formatters.py` (Rich tables, progress spinners), `prompts.py` |
| **Textual TUI Widgets / State** | `src/rca/tui/` | `widgets/`, `services/` |
| **LLM Prompts / Tokens / Tool Parsing** | `src/rca/agents/` | `parsers.py`, `token_counter.py` |

*Pragmatic Rule of 3:* Small pure-Python helpers can start in `rca/shared/helpers.py`; as soon as 3+ functions share a specific domain (e.g., dates or string formatting), extract them into a dedicated module (`rca/shared/dates.py`).

---

## 3. Deep Dive: `application/`, `infrastructure/`, and `cli/` vs. `tui/`

### 3.1 `application/` vs. `infrastructure/` (Clean Architecture & DDD Layers)

These two layers solve complementary problems as an application grows beyond simple scripts:
- **`application/` answers:** *"What use cases should the application perform?"*
- **`infrastructure/` answers:** *"How does the application talk to external filesystems, databases, caches, and APIs?"*

#### `src/rca/application/` — Use-Case Orchestration & Ports
While `core/` holds pure domain math and transformations (RFM scoring, cohort retention matrices, schema rules), user-facing features often require coordinating multiple steps: e.g., *"Load the latest customer dataset, compute RFM segments + cohort retention, persist the summary, and return top at-risk accounts."*

- **`services/` (`analytics_service.py`, `pipeline_service.py`, `chat_service.py`):** Coordinates multi-step workflows across `core/`, `agents/`, and storage ports so `api/`, `cli/`, and `tui/` all call one shared use case instead of duplicating glue code.
- **`ports/`:** Defines lightweight Python `Protocol` interfaces (e.g., `TransactionRepository`, `ArtifactStore`) that `application/` needs without coupling to a specific database or cloud SDK.
- **`schemas/`:** Transport-agnostic DTOs (commands, query filters, result objects) shared across API, CLI, TUI, and Agents.
- **When to introduce (and anti-pattern warning):** Do **not** create pass-through service classes just to wrap single `core/` functions 1-to-1. Introduce `application/services/` when 2+ delivery interfaces (`api`, `cli`, `tui`, `agents`) share multi-step coordination, caching, authorization, or transactional rules.

#### `src/rca/infrastructure/` — External System Adapters
Isolates all I/O implementations, third-party SDKs, and network/storage drivers away from business rules:
- **`storage/`:** Local CSV/Parquet/Excel readers & writers, plus cloud object storage adapters (S3, Azure Blob, GCS).
- **`persistence/`:** Database engines, SQL queries, and repository implementations (PostgreSQL, DuckDB, SQLite for chat history or analytical marts).
- **`llm/`:** Model provider clients, retry/rate-limit wrappers, and model factories (OpenAI, Gemini, Anthropic, Azure OpenAI, local Ollama).
- **`cache/`:** Redis or disk-cache implementations.
- **Dependency Inversion Rule:** `infrastructure/` **implements** the `Protocol` ports defined by inner layers and is wired in via dependency injection (`api/dependencies.py`, `cli/app.py`)—`core/` never imports `infrastructure/`.
- **Pragmatic Lightweight Starting Point:** Before multiple backends exist, keeping `core/analytics/` functions pure (`pd.DataFrame` in → `pd.DataFrame` out) and isolating file reads/writes in a single storage module gives you clean separation without premature boilerplate; promote to `src/rca/infrastructure/` as soon as databases, cloud buckets, or multiple LLM/cache backends enter the project.

---

### 3.2 `cli/` (Typer) vs. `tui/` (Textual): Dual Terminal Interfaces

`cli/` and `tui/` serve fundamentally different terminal workflows while sharing one `rca` command entrypoint:

| Capability | `src/rca/cli/` (Typer + Rich) | `src/rca/tui/` (Textual + Rich) |
| :--- | :--- | :--- |
| **Primary Mode** | Non-interactive, flag/argument driven | Full-screen, keyboard/mouse interactive |
| **Shell Scripting & Pipes** | Yes (`rca analyze rfm --format json`) | No |
| **CI/CD & Cron Automation** | Yes (`rca pipeline run --stage all`) | No |
| **One-Shot Agent Query** | Yes (`rca chat -q "Top Q4 cohorts"`) | Optional |
| **Multi-Turn Streaming Chat** | Basic | Rich (scrollable history, live tool status) |
| **Multi-Screen Dashboards & Tables** | Static snapshots | Interactive sorting, filtering & live logs |

#### Unified Entrypoint & Lazy-Import Pattern (Critical for CLI Speed)
Bind `[project.scripts]` in `pyproject.toml` to `rca = "rca.cli.app:app"`, and expose `rca tui` as a subcommand that **lazy-imports** Textual inside the function body:

```python
# src/rca/cli/app.py
import typer

from rca.cli.commands import analyze, chat, pipeline

app = typer.Typer(name="rca", help="Retail Customer Analysis CLI & TUI")
app.add_typer(pipeline.app, name="pipeline")
app.add_typer(analyze.app, name="analyze")
app.add_typer(chat.app, name="chat")


@app.command()
def tui() -> None:
    """Launch the interactive Textual terminal application."""
    # Lazy import keeps `rca --help` and CI commands fast and avoids requiring
    # Textual in minimal headless/CI container installs if made optional.
    from rca.tui.app import run_tui

    run_tui()
```

---

## 4. Summary of All Directory Responsibilities

### Python Package (`src/rca/`)
- **`shared/`:** Cross-cutting foundation (`config.py`, `helpers.py`, `logger.py`, `exceptions.py`, `constants.py`). Zero imports from upper layers or delivery frameworks.
- **`core/`:** Framework-independent domain logic, ETL `components/`, `pipelines/`, and `analytics/` calculations.
- **`application/`:** Use-case `services/`, `ports/` (`Protocol` interfaces), and transport-agnostic `schemas/`.
- **`infrastructure/`:** Concrete adapters for `storage/`, `persistence/`, `llm/`, and `cache/`.
- **`agents/`:** AI orchestration (`prompts/`, `tools/`, `workflows/`, `memory/`, `guardrails/`) consuming `core` / `application` capabilities.
- **`api/`:** FastAPI HTTP/SSE delivery layer (`app.py`, `dependencies.py`, `middleware.py`, `schemas/`, `routers/`). Zero domain math.
- **`cli/`:** Scriptable Typer + Rich command adapter (`app.py`, `formatters.py`, `commands/`).
- **`tui/`:** Interactive Textual terminal app (`app.py`, `screens/`, `widgets/`, `styles/`, UI-adapter `services/`).

### Root Runtimes, Assets & Tooling
- **`ui/`:** Next.js (TypeScript) web application housing analytical dashboards and the OpenUI generative-UI chatbot, communicating with Python strictly via `rca.api`.
- **`bi/powerbi/`:** Authored Power BI Project assets (`.pbip`, `.Report/`, `.SemanticModel/` TMDL, `themes/`), separated from generated exports in `reports/`.
- **`data/`:** Git-ignored local development data lakehouse (`external/`, `raw/`, `interim/`, `processed/`, `final/`) documented by `README.md` and `DICTIONARY.md`.
- **`notebooks/`:** Numbered research & EDA sandbox (`01_...`, `02_...`). Proven logic is refactored into `src/rca/core/analytics/`.
- **`reports/`:** Machine-generated static outputs (`figures/`, `exports/`). Safe to delete and regenerate.
- **`docs/`:** Architecture specs (`architecture/`), decision records (`adr/`), and engineering guides.
- **`tests/`:** `unit/` (fast isolated domain/service tests), `integration/` (FastAPI `TestClient`, Typer `CliRunner`, storage/pipeline tests), and `e2e/` (end-to-end system flows).
- **`.github/` & `deploy/`:** Path-filtered CI/CD workflows, Dependabot config, Dockerfiles, and `docker-compose.yml`.

---

## 5. Dependency Direction (The Golden Rule)

Dependencies always point **inward** toward pure domain logic (`rca.core`):

```mermaid
flowchart TD
    subgraph Delivery["Runtimes & Delivery Layers"]
        UI["ui/ (Next.js + OpenUI)"] -- "HTTP / SSE" --> API["rca.api (FastAPI)"]
        CLI["rca.cli (Typer)"]
        TUI["rca.tui (Textual)"]
        PBI["bi/powerbi/ (.pbip)"]
    end

    API --> APP["rca.application (Use-Case Services & Ports)"]
    CLI --> APP
    TUI --> APP

    APP --> AGENTS["rca.agents (Prompts, Tools, Workflows)"]
    APP --> CORE["rca.core (Domain, ETL & Analytics)"]
    AGENTS -- "Tool Calls" --> CORE

    INFRA["rca.infrastructure (Storage, DB, LLM, Cache)"] -. "Implements Ports / DI" .-> APP
    INFRA --> DATA[("Storage / DB / data/final/")]
    PBI -- "Reads Certified Marts" --> DATA

    SHARED["rca.shared (config, helpers, logger, exceptions)"]
    CORE -.-> SHARED
    APP -.-> SHARED
    AGENTS -.-> SHARED
    INFRA -.-> SHARED
    API -.-> SHARED
    CLI -.-> SHARED
    TUI -.-> SHARED
```

### Strict Layer Invariants
1. **`core/` is pure:** Never imports `fastapi`, `typer`, `textual`, agent frameworks, or cloud/database SDKs.
2. **Delivery layers are isolated peers:** `api/`, `cli/`, and `tui/` never import one another (except `cli` lazy-launching `tui.app:run_tui`).
3. **`ui/` is runtime-isolated:** Talks to Python exclusively over HTTP/SSE through `rca.api`.
4. **`infrastructure/` plugs in via Dependency Injection:** Implements ports/interfaces rather than being hardcoded inside `core/`.
5. **`shared/` sits at the base:** Contains zero domain logic and zero imports from any other `rca.*` subpackage.

---

## 6. Progressive Adoption Guide (Don't Build Everything on Day 1)

Use this priority matrix when bootstrapping this project or starting a new repository from this blueprint:

| Stage | Folders to Introduce | Trigger / Justification |
| :--- | :--- | :--- |
| **P0 — Foundation (Done)** | `config/`, `src/rca/{shared,core}`, `tests/{unit,integration}` | Core ETL pipelines, validated schemas, editable `uv` package, and automated tests. |
| **P1 — Core Interfaces & AI** | `src/rca/api/`, `src/rca/cli/`, `src/rca/agents/`, `.env.example` | Expose core analytics over REST/SSE, add scriptable `rca` CLI commands, and wire LLM agent tools. |
| **P2 — Rich Experiences & Orchestration** | `ui/`, `bi/powerbi/`, `src/rca/application/`, `src/rca/tui/` (optional) | Build Next.js + OpenUI web app, Power BI dashboards, shared `application/services/` across interfaces, and Textual TUI if interactive terminal workflows warrant it. |
| **P3 — Scale & External Backends** | `src/rca/infrastructure/`, `deploy/`, `.github/workflows/`, `tests/e2e/` | Introduce cloud storage (S3/Blob), databases (Postgres/DuckDB), Redis caching, containers, and automated CI/CD pipelines. |

---

## 7. Phase 1 Migration Map (Completed)

Phase 1 migrated the initial repository layout into the `src/rca/` and `config/` foundation:

| Previous Path | Current Path | Notes |
| :--- | :--- | :--- |
| `conf/configs.yaml` | `config/configs.yaml` | Renamed `conf/` → `config/` |
| `conf/schema.yaml` | `config/schema.yaml` | Anchored via `PROJECT_ROOT` in `constants.py` |
| `src/constants.py` | `src/rca/shared/constants.py` | Exposes `PROJECT_ROOT`, `CONFIGS`, and `SCHEMA` |
| `src/exceptions.py` | `src/rca/shared/exceptions.py` | Unchanged behavior, `rca.shared` import |
| `src/logger.py` | `src/rca/shared/logger.py` | Unchanged behavior, `rca.shared` import |
| `src/utils/basic_utils.py` (`read_yaml`) | `src/rca/shared/config.py` | Ready to pair with `pydantic-settings` + `.env` |
| `src/utils/basic_utils.py` (`create_directories`, `unzip_file`) | `src/rca/shared/helpers.py` | Removed `src/utils/` folder |
| `src/components/*.py` | `src/rca/core/components/*.py` | Pure ETL step implementations |
| `src/pipelines/*.py` | `src/rca/core/pipelines/*.py` | Stage 01–03 orchestrators |
| `main.py` | `src/rca/core/pipelines/runner.py` | Exposed as `rca-etl` until Typer `rca` CLI is added |
