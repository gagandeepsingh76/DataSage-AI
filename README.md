<div align="center">

# DataSage AI

### Auditable Agentic CSV & Excel Data Analyst

**Plan with AI. Compute with Pandas. Verify deterministically. Explain with evidence.**

[![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)](backend/requirements.txt)
[![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)](backend/app/main.py)
[![Next.js](https://img.shields.io/badge/Next.js-16.2.12-000000?logo=nextdotjs&logoColor=white)](frontend/package.json)
[![TypeScript](https://img.shields.io/badge/TypeScript-5-3178C6?logo=typescript&logoColor=white)](frontend/package.json)
[![Pandas](https://img.shields.io/badge/Pandas-150458?logo=pandas&logoColor=white)](backend/app/tools/pandas_engine.py)
[![Pydantic](https://img.shields.io/badge/Pydantic-v2-E92063?logo=pydantic&logoColor=white)](backend/requirements.txt)
[![Google Gemini](https://img.shields.io/badge/Gemini-Planner-4285F4?logo=google&logoColor=white)](backend/app/agents/providers.py)
[![Vercel](https://img.shields.io/badge/Frontend-Vercel-000000?logo=vercel&logoColor=white)](https://data-sage-ai-rho.vercel.app)
[![Render](https://img.shields.io/badge/Backend-Render-46E3B7?logo=render&logoColor=white)](https://datasage-ai-1j6g.onrender.com/health)
[![Pytest](https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white)](backend/tests)

[Live Demo](https://data-sage-ai-rho.vercel.app) |
[API Docs](https://datasage-ai-1j6g.onrender.com/docs) |
[Architecture](docs/ARCHITECTURE.md) |
[Benchmarks](sample_outputs/benchmark_summary.md) |
[Local Setup](#local-development) |
[GitHub Repository](https://github.com/gagandeepsingh76/DataSage-AI)

</div>

---

## Live Demo

Try the deployed application: **[data-sage-ai-rho.vercel.app](https://data-sage-ai-rho.vercel.app)**

Upload a CSV/XLSX dataset, inspect the generated profile, ask an analytical question, and receive a computed answer with verification checks, supporting evidence, and a visualization when the selected plan asks for one.

> The backend runs on a Render free instance. The first request after inactivity may take a little longer while the service wakes up.

No fabricated screenshots are included in this README. The diagrams below are implementation diagrams based on the repository code.

## The Problem

Many "chat with CSV" prototypes blur two very different jobs: understanding the user's question and computing the answer. That creates reliability problems:

- LLM arithmetic is not deterministic enough for trusted numerical analysis.
- A model may infer or summarize values instead of calculating them from rows.
- Letting an LLM generate and execute arbitrary Python can create security and reproducibility risk.
- Answers without evidence tables or verification checks are hard to audit.

DataSage AI separates semantic planning from numerical computation.

## The DataSage Approach

DataSage AI follows a deliberately constrained pipeline:

```text
PLAN -> EXECUTE -> VERIFY -> EXPLAIN
```

| Stage | What Happens | Implementation |
|---|---|---|
| `PLAN` | Convert a natural-language question into a typed analytical plan. | `AnalysisPlan` Pydantic schema, Gemini planner when configured, heuristic fallback otherwise |
| `EXECUTE` | Run deterministic Pandas operations over the uploaded dataframe. | Whitelisted engine in `backend/app/tools/pandas_engine.py` |
| `VERIFY` | Check that the result is grounded, finite, non-empty, and logically sane. | `VerificationEngine` in `backend/app/services/grounding.py` |
| `EXPLAIN` | Return a natural-language answer with evidence rows, warnings, chart spec, and audit data. | `AnswerSynthesizer`, `EvidenceTable`, `VisualizationBuilder`, React UI |

The core philosophy is simple: **never ask an LLM to guess your data numbers.**

## Architecture

```mermaid
flowchart TD
    U[User] --> F[Next.js Frontend on Vercel]
    F --> H[GET /health]
    F --> UP[POST /api/datasets/upload]
    F --> Q[POST /api/datasets/:id/query]

    UP --> V[File Validation<br/>csv, xlsx, xls; max upload MB]
    V --> P[Dataset Profiler<br/>schema, stats, quality flags, preview]
    P --> S[In-Memory Dataset Storage]

    Q --> S
    Q --> AP[Agent Planner]
    AP --> GP[Gemini Provider<br/>gemini-2.5-flash]
    AP --> HP[Heuristic Fallback Planner]
    GP --> PLAN[Typed AnalysisPlan]
    HP --> PLAN

    PLAN --> PE[Deterministic Pandas Engine]
    PE --> E[EvidenceTable]
    E --> VE[Verification Engine]
    VE --> AS[Grounded Answer Synthesizer]
    E --> VB[Visualization Spec Builder]
    AS --> R[QueryResponse]
    VB --> R
    R --> F
```

## Request Lifecycle

```mermaid
sequenceDiagram
    participant User
    participant Frontend as Next.js Frontend
    participant API as FastAPI Backend
    participant Profiler as DatasetProfiler
    participant Planner as AgentPlanner
    participant Engine as PandasEngine
    participant Verifier as VerificationEngine

    User->>Frontend: Upload CSV/XLS/XLSX
    Frontend->>API: POST /api/datasets/upload
    API->>Profiler: Parse and profile dataset
    Profiler-->>API: DatasetOverview
    API-->>Frontend: dataset_id, schema, quality insights, preview

    User->>Frontend: Ask analytical question
    Frontend->>API: POST /api/datasets/{id}/query
    API->>Planner: Create AnalysisPlan
    Planner-->>API: Pydantic plan + warnings
    API->>Engine: Execute plan with Pandas
    Engine-->>API: EvidenceTable
    API->>Verifier: Run verification checks
    Verifier-->>API: status + confidence score
    API-->>Frontend: Answer, plan, evidence, visualization, audit data
```

## Why DataSage Is Different

| Capability | Typical LLM-only CSV Chat | DataSage AI |
|---|---|---|
| Planning | Free-form model reasoning | Typed `AnalysisPlan` with explicit intent, metrics, dimensions, filters, aggregation, sort, and visualization |
| Numerical computation | May be inferred or calculated by the model | Deterministic Pandas execution |
| Code execution | Some systems generate runnable Python | DataSage uses whitelisted Pandas operations, with no arbitrary `eval()` or `exec()` of LLM output |
| Verification | Often absent or implicit | Post-computation verification checks with status and confidence score |
| Evidence | Answer may not expose source rows | Evidence table includes columns used, row counts before/after filtering, data rows, and column types |
| Fallback behavior | Often depends entirely on model availability | Heuristic planner runs when Gemini is not configured or planner generation fails |
| Auditability | Prompt/answer oriented | Plan, warnings, verification checks, evidence, and elapsed time are returned to the UI |

## Features

- CSV, XLSX, and XLS upload extensions are accepted; Excel parsing is handled through OpenPyXL.
- File-size validation via `MAX_UPLOAD_MB` and allowed-extension validation.
- Dataset profiling with row count, column count, duplicate row count, semantic column categories, missing values, unique counts, sample values, and numeric min/max/mean/median/std.
- Data quality insights for duplicate rows, high-missing columns, constant columns, and formatted string numerics.
- Natural-language analytical questions converted into typed Pydantic plans.
- Gemini planner support using `gemini-2.5-flash` when `GEMINI_API_KEY` and `LLM_PROVIDER=gemini` are configured.
- Deterministic heuristic planner fallback.
- Deterministic Pandas execution for aggregations, grouping, sorting, limiting, filtering, percentage share, growth calculations, date bucketing, and IQR outlier detection.
- Verification statuses: `VERIFIED`, `PARTIALLY_VERIFIED`, `INSUFFICIENT_DATA`, and `INVALID_QUESTION`.
- Confidence score derived from passed verification checks.
- Evidence table with in-UI filtering and CSV export.
- Recharts visualizations for returned visualization specs.
- Collapsible audit drawer showing the analysis plan and verification checks.
- Project benchmark artifacts over the included e-commerce sample dataset.

## Supported Analysis Types

Support is defined by the `AnalysisPlan` schema and `PandasEngine` execution path. Gemini can produce richer plans when configured; the deterministic fallback is intentionally simpler and keyword based.

| Analysis Type | Intent | Example Question |
|---|---|---|
| Aggregation | `simple_aggregation` | "What is the average value of y?" |
| Ranking | `ranking` | "Which region generated the most revenue?" |
| Filtering before aggregation | `filtering` or filtered plan | "What is total profit where category is Electronics?" |
| Group comparison | `group_comparison` | "Compare revenue by region." |
| Percentage share | `percentage_share` | "What percentage of revenue does each region contribute?" |
| Time trend | `time_trend` | "Show monthly revenue over time." |
| Growth rate | `growth_rate` | "Which month grew fastest in revenue?" |
| Distribution-style summary | `distribution` | "What is the distribution of unit prices?" |
| Outlier detection | `outlier_detection` | "Are there unusual transactions in revenue?" |
| Multi-step planning | `multi_step` | Represented in the schema for planner output; execution still uses the implemented Pandas primitives |

## Dataset Profiling

Immediately after upload, the backend parses the file and returns a `DatasetOverview`:

| Profile Field | Description |
|---|---|
| `dataset_id` | Short generated ID for the in-memory dataset session |
| `filename`, `file_size_bytes` | Sanitized filename and uploaded byte size |
| `row_count`, `column_count` | Dataset shape |
| `duplicated_row_count` | Count of duplicate rows detected by Pandas |
| `columns` | Per-column name, normalized name, dtype, semantic category, samples, missing count/percentage, unique count, numeric stats where applicable |
| `quality_insights` | Structured data quality flags and recommendations |
| `preview_rows` | First 10 rows, JSON-sanitized for frontend display |

Semantic categories are inferred with deterministic heuristics: `identifier`, `datetime`, `currency`, `percentage`, `numeric`, `boolean`, `categorical`, `free_text`, and `unknown`.

## Verification & Trust

The verification layer does not claim mathematical proof. It provides a practical post-execution safety check before the UI presents an answer.

Implemented checks:

| Check | Purpose |
|---|---|
| Non-empty computation output | Confirms the plan returned at least one evidence row |
| Filter non-zero row match | Confirms rows remained after filters were applied |
| Numeric finiteness and sanity | Rejects `NaN` and infinite numeric outputs |
| Schema column grounding | Confirms the evidence records grounded dataset columns used by the computation |
| Percentage logical boundary | For share percentages, checks values stay within 0-100% |

The `confidence_score` is the ratio of passed checks to total checks, rounded to two decimals. `VERIFIED` means all applicable checks passed; `PARTIALLY_VERIFIED` means the result passed enough checks to remain usable but with reduced confidence.

## Safe Execution Model

DataSage AI does **not** execute arbitrary LLM-generated Python with `eval()` or `exec()`.

The Pandas engine executes a bounded vocabulary:

| Primitive | Implementation Behavior |
|---|---|
| Filtering | `==`, `!=`, `>`, `>=`, `<`, `<=`, `contains`, `in` |
| Aggregation | `sum`, `mean`, `median`, `count`, `count_distinct`, `min`, `max`, `std` |
| Grouping | `groupby(...).agg(...)` or grouped row counts |
| Ranking | Sort by selected metric, ascending or descending, with optional limit |
| Percentage share | Adds `{metric}_share_pct` from grouped metric totals |
| Growth | Adds `{metric}_change` and `{metric}_growth_pct` with Pandas `diff()` and `pct_change()` |
| Time series | Parses configured time column and buckets by day, month, quarter, or year |
| Outliers | Uses the 1.5x IQR rule against the selected metric |

## Tech Stack

| Layer | Technology | Purpose |
|---|---|---|
| Frontend | Next.js 16.2.12, React 19.2.4, TypeScript 5 | App Router UI and typed client code |
| Styling | Tailwind CSS 4 | Dashboard styling |
| Visualization | Recharts 3.10.1 | Bar, line, pie, scatter/histogram-style chart rendering |
| Icons | Lucide React 1.28.0 | Interface iconography |
| Backend | Python, FastAPI, Uvicorn | HTTP API and request lifecycle |
| Data engine | Pandas, NumPy, OpenPyXL | CSV/Excel parsing, profiling, deterministic computation |
| Schemas | Pydantic v2 | Typed plans, profiles, responses, verification results |
| AI planning | Google Gemini via `google-genai` | Structured analytical planning when configured |
| Testing | Pytest, HTTPX/TestClient | Backend unit and integration tests |
| Deployment | Vercel, Render | Hosted frontend and backend |

## Repository Structure

```text
DataSage-AI/
|-- backend/
|   |-- app/
|   |   |-- agents/        # Gemini provider, heuristic fallback, plan repair
|   |   |-- api/           # FastAPI routes
|   |   |-- core/          # Runtime settings
|   |   |-- schemas/       # Pydantic request/response models
|   |   |-- services/      # Profiler, in-memory storage, grounding, verification
|   |   |-- tools/         # Deterministic Pandas engine
|   |   `-- utils/         # Upload validation and filename sanitization
|   `-- tests/             # Backend pytest suite
|-- frontend/
|   |-- app/               # Next.js app entry and global styles
|   |-- components/        # Upload, profile, query, answer, chart, benchmark views
|   |-- lib/               # API client
|   |-- public/            # Static frontend assets and sample CSV copy
|   `-- types/             # TypeScript mirrors of backend schemas
|-- docs/                  # Architecture and tradeoff notes
|-- sample_data/           # Generated e-commerce CSV/XLSX sample dataset
|-- sample_outputs/        # Benchmark generator and saved benchmark outputs
|-- .env.example
|-- render.yaml
`-- README.md
```

## API Overview

Production API docs: **[datasage-ai-1j6g.onrender.com/docs](https://datasage-ai-1j6g.onrender.com/docs)**

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/` | Basic API metadata |
| `GET` | `/health` | Health check with service version and configured LLM provider |
| `POST` | `/api/datasets/upload` | Upload and profile a CSV/XLS/XLSX file |
| `GET` | `/api/datasets/{dataset_id}/profile` | Fetch stored profile for an uploaded dataset |
| `GET` | `/api/datasets/{dataset_id}/preview?limit=50` | Fetch preview rows for a dataset |
| `POST` | `/api/datasets/{dataset_id}/query` | Plan, execute, verify, explain, and visualize an analytical question |
| `DELETE` | `/api/datasets/{dataset_id}` | Delete an in-memory dataset session |

Health endpoint: **[datasage-ai-1j6g.onrender.com/health](https://datasage-ai-1j6g.onrender.com/health)**

## Benchmarks

The repository includes a project benchmark suite over [`sample_data/ecommerce_sales.csv`](sample_data/ecommerce_sales.csv), a synthetic 150-row e-commerce dataset generated by [`sample_data/generate_sample_data.py`](sample_data/generate_sample_data.py).

Saved artifacts:

- [`sample_outputs/benchmark_results.json`](sample_outputs/benchmark_results.json)
- [`sample_outputs/benchmark_summary.md`](sample_outputs/benchmark_summary.md)
- [`sample_outputs/generate_benchmark_results.py`](sample_outputs/generate_benchmark_results.py)

The saved benchmark output contains 10 analytical questions covering aggregation, ranking, group comparison, percentage share, time trend, growth rate, distribution-style output, outlier detection, and multi-step-style prompts. In the checked-in benchmark artifacts, all 10 entries report `VERIFIED` with `1.0` confidence.

These are project benchmark cases for regression and demonstration, not an industry-standard benchmark.

### Small Deployed Smoke Test

A deployed UI smoke test was run with an XY CSV containing 1,500 rows and two numeric columns, `x` and `y`.

| Question | Deterministic Result | UI Verification |
|---|---:|---|
| "What is the average value of y?" | `58.263519255333335` | `VERIFIED` with 100% confidence and supporting evidence |

This example demonstrates the intended execution path for one dataset. It is not a claim of universal 100% accuracy.

## Testing

Backend tests cover profiling, planner behavior and column repair, Pandas execution, verification behavior, health routing, and upload/query/delete API flow.

Run:

```bash
cd backend
python -m pytest tests
```

Latest local validation in this workspace: `10 passed`, with one Starlette/httpx deprecation warning from the installed test client stack.

## Local Development

### Backend

```bash
cd backend
python -m venv venv
```

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt

$env:LLM_PROVIDER="gemini"
$env:GEMINI_API_KEY="your_gemini_api_key"
$env:MAX_UPLOAD_MB="25"
$env:MAX_ROWS="100000"
$env:FRONTEND_ORIGINS="http://localhost:3000,http://127.0.0.1:3000"

uvicorn app.main:app --reload --port 8000
```

macOS/Linux:

```bash
source venv/bin/activate
pip install -r requirements.txt

export LLM_PROVIDER=gemini
export GEMINI_API_KEY=your_gemini_api_key
export MAX_UPLOAD_MB=25
export MAX_ROWS=100000
export FRONTEND_ORIGINS=http://localhost:3000,http://127.0.0.1:3000

uvicorn app.main:app --reload --port 8000
```

The backend reads environment variables from the process environment via `os.getenv`. [`.env.example`](.env.example) documents the expected values; do not put real secrets in version control.

### Frontend

```bash
cd frontend
npm install
```

Create `frontend/.env.local`:

```env
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
```

Run:

```bash
npm run dev
```

Open **[http://localhost:3000](http://localhost:3000)**.

## Environment Variables

| Variable | Required? | Used By | Description | Example |
|---|---|---|---|---|
| `LLM_PROVIDER` | No | Backend | Selects Gemini provider when set to `gemini`; otherwise fallback planner is used | `gemini` |
| `GEMINI_API_KEY` | No | Backend | Enables Gemini planning. If missing or initialization fails, DataSage falls back to the heuristic planner | `your_gemini_api_key` |
| `MAX_UPLOAD_MB` | No | Backend | Maximum accepted upload size in MB | `25` |
| `MAX_ROWS` | Configured but not currently enforced | Backend settings | Present in settings and deployment config; current upload validation does not reject by row count | `100000` |
| `FRONTEND_ORIGINS` | No | Backend | Comma-separated CORS allowlist | `http://localhost:3000,http://127.0.0.1:3000` |
| `NEXT_PUBLIC_API_BASE_URL` | No | Frontend | Backend API base URL; defaults to `http://localhost:8000` | `http://localhost:8000` |

## Deployment

Current verified deployment:

| Layer | Platform | URL |
|---|---|---|
| Frontend | Vercel | [https://data-sage-ai-rho.vercel.app](https://data-sage-ai-rho.vercel.app) |
| Backend API | Render | [https://datasage-ai-1j6g.onrender.com](https://datasage-ai-1j6g.onrender.com) |
| Health | Render | [https://datasage-ai-1j6g.onrender.com/health](https://datasage-ai-1j6g.onrender.com/health) |
| API Docs | Render | [https://datasage-ai-1j6g.onrender.com/docs](https://datasage-ai-1j6g.onrender.com/docs) |
| Repository | GitHub | [https://github.com/gagandeepsingh76/DataSage-AI](https://github.com/gagandeepsingh76/DataSage-AI) |

```text
Vercel frontend
  -> Render FastAPI backend
  -> Gemini planner when configured, otherwise heuristic fallback
  -> Pandas execution engine
  -> verification + grounded response
```

Render deployment is configured in [`render.yaml`](render.yaml). The backend service uses environment variables for secrets and runtime settings; deployment secrets are not stored in the repository.

## Design Decisions & Tradeoffs

Key tradeoffs are documented in [`docs/TRADEOFFS.md`](docs/TRADEOFFS.md):

- Deterministic Pandas primitives instead of unrestricted generated code.
- Structured Pydantic plans instead of free-form reasoning as the execution contract.
- LLMs choose the computation plan; Pandas performs the arithmetic.
- Gemini provider abstraction plus deterministic heuristic fallback.
- In-memory dataset sessions for simple deployment, with the tradeoff that sessions reset when the backend restarts.
- Free hosting keeps the demo accessible, with possible Render cold starts after inactivity.

## Limitations

- Analytical coverage is limited to the implemented `AnalysisPlan` fields and Pandas engine primitives.
- Complex statistics, forecasting, modeling, joins, and multi-dataset reasoning are not implemented.
- Dataset sessions are stored in memory and disappear when the backend process restarts.
- `MAX_ROWS` exists in settings, but the current validator enforces file size and extension, not row count.
- The heuristic fallback does not understand every natural-language filter; Gemini planning is better suited for richer plans when configured.
- The chart layer renders `scatter` and `histogram` specs through the current bar-chart fallback path.
- Render free instances may cold-start after inactivity.

## Roadmap

Future work that fits the current architecture:

- Persistent dataset sessions and query history.
- More statistical tools and richer distribution outputs.
- SQL/database connectors.
- Multi-dataset analysis.
- Downloadable analysis reports.
- Expanded visualization selection.
- Stronger semantic column inference and filter extraction.
- Streaming analysis progress for longer jobs.

## Engineering Highlights

- Strongly typed Pydantic plan contract between the planner and execution engine.
- Provider abstraction for Gemini plus deterministic fallback planning.
- No arbitrary execution of LLM-generated Python.
- Deterministic Pandas computations with evidence rows returned to the UI.
- Explicit verification status, checks, confidence score, warnings, and elapsed time.
- Frontend/backend separation with typed TypeScript interfaces mirroring backend schemas.
- Project benchmark artifacts and focused backend test coverage.
- Public deployment split across Vercel and Render.

## Documentation

- [Architecture Specification](docs/ARCHITECTURE.md)
- [Engineering Tradeoffs](docs/TRADEOFFS.md)
- [Benchmark Summary](sample_outputs/benchmark_summary.md)
- [Benchmark Results JSON](sample_outputs/benchmark_results.json)
- [Sample Data](sample_data/)
- [FastAPI Docs](https://datasage-ai-1j6g.onrender.com/docs)

## Author

**Gagandeep Singh**
