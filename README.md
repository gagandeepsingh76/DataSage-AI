# DataSage AI — Agentic Data Research Analyst

> **AI analysis you can verify.**  
> Never ask an LLM to guess your dataset numbers. DataSage AI plans the analysis, computes deterministic Pandas arithmetic, verifies the post-execution results, and presents transparent grounded evidence.

---

## 💡 Problem & Solution

### The Problem
Generic "Chat-with-CSV" wrappers suffer from critical flaws:
1. **Numerical Hallucinations**: Asking an LLM to calculate totals, growth rates, or averages directly leads to invented numerical values.
2. **Unsafe Code Execution**: Executing arbitrary LLM-generated Python strings via `eval()` or `exec()` poses severe security (RCE) and reliability risks.
3. **Black Box Reasoning**: Users cannot audit *how* an answer was calculated or *whether* the calculation was verified against dataset constraints.

### The Solution: DataSage AI Pipeline
DataSage AI enforces a strict, auditable 4-step pipeline:

$$\text{PLAN} \longrightarrow \text{EXECUTE} \longrightarrow \text{VERIFY} \longrightarrow \text{EXPLAIN}$$

- **Plan**: An LLM (Google Gemini API with deterministic heuristic fallback) translates natural language questions into a strongly typed Pydantic `AnalysisPlan`.
- **Execute**: Deterministic Python / Pandas tool primitives perform exact mathematical operations over uploaded dataset rows.
- **Verify**: A post-execution verification engine runs multi-point sanity checks (schema column presence, finite number checks, non-empty filter match, 0-100% percentage share bounds).
- **Explain**: Synthesizes natural-language answers strictly grounded in calculated evidence tables, complete with interactive Recharts visualizations and full computational audit logs.

---

## 🚀 Key Features

- **Multi-Format Dataset Ingestion**: Load `.CSV`, `.XLSX`, and `.XLS` files up to 25 MB / 100,000 rows.
- **Automated Dataset Profiler**: Instantly calculates metadata, inferred semantic categories (`currency`, `datetime`, `categorical`, `identifier`, `numeric`, `percentage`), missing value %, duplicates, and numeric statistics (mean, min, max, std, quartiles).
- **Data Quality Insights Panel**: Automatically flags missing-heavy columns, constant values, duplicate rows, and string-formatted currency/percentages.
- **Auditable Analysis Planner**: Pydantic structured schemas for intent classification (`ranking`, `growth_rate`, `percentage_share`, `time_trend`, `outlier_detection`, `group_comparison`).
- **Safe Deterministic Pandas Engine**: Executes whitelisted Pandas primitives without unsafe code evaluation (`eval`/`exec`).
- **Post-Execution Verification Layer**: Computes verification status (`VERIFIED`, `PARTIALLY_VERIFIED`, `INSUFFICIENT_DATA`) and confidence scores.
- **Evidence-First Output**: Interactive, paginated evidence data tables with one-click CSV download.
- **Dynamic Recharts Visualizations**: Auto-selects bar charts, line charts, pie charts, or scatter plots matching analytical intent.
- **10 Benchmark Analytical Questions**: Pre-computed demonstration suite covering aggregations, ranking, filtering, group comparisons, share %, trends, growth rates, distributions, outlier detection, and multi-step queries.

---

## 🏗️ Monorepo Repository Structure

```text
datasage-ai/
├── frontend/                     # Next.js (App Router, TypeScript, Tailwind CSS, Recharts, Lucide)
│   ├── app/                      # Main dashboard page, layout, styles
│   ├── components/               # Header, FileUpload, DatasetProfileView, QuerySection, AnswerCard, ChartView, ArchitectureView, BenchmarkView
│   ├── lib/                      # API client (`api.ts`)
│   ├── types/                    # TypeScript interfaces matching Pydantic schemas
│   └── public/                   # Static assets & sample dataset
├── backend/                      # Python FastAPI Application
│   ├── app/
│   │   ├── main.py               # FastAPI app entrypoint & CORS middleware
│   │   ├── api/                  # REST endpoints (`/health`, `/api/datasets/*`)
│   │   ├── core/                 # Config & settings
│   │   ├── schemas/              # Pydantic models (AnalysisPlan, VerificationResult, QueryResponse, Profile)
│   │   ├── services/             # Profiler, Storage, VerificationEngine, AnswerSynthesizer
│   │   ├── agents/               # Agent Planner & LLM Providers (Gemini + Heuristic Fallback)
│   │   ├── tools/                # Deterministic Pandas Tool Engine
│   │   └── utils/                # File validators & helper functions
│   ├── tests/                    # Pytest test suite (profiler, tools, planner, verification, API)
│   └── requirements.txt          # Python dependencies
├── sample_data/                  # Synthetic benchmark datasets (`ecommerce_sales.csv`, `.xlsx`)
├── sample_outputs/               # Saved benchmark Q&A results (`benchmark_results.json`, `benchmark_summary.md`)
├── docs/                         # ARCHITECTURE.md, TRADEOFFS.md
├── render.yaml                   # Backend Render deployment configuration
├── .env.example                  # Environment configuration template
└── README.md                     # Documentation
```

---

## 🛠️ Local Installation & Setup Guide

### Prerequisites
- **Python**: `3.11+`
- **Node.js**: `v20+` and `npm`

### 1. Backend Setup

```bash
# Navigate to monorepo root
cd "datasage-ai"

# Create virtual environment
python -m venv backend/venv

# Activate virtual environment (Windows PowerShell)
.\backend\venv\Scripts\Activate.ps1

# Install backend dependencies
pip install -r backend/requirements.txt

# Run backend Pytest test suite
cd backend
python -m pytest tests
cd ..

# Start FastAPI backend server (runs on http://localhost:8000)
.\backend\venv\Scripts\python -m uvicorn app.main:app --app-dir backend --reload --port 8000
```

### 2. Frontend Setup

Open a new terminal window:

```bash
# Navigate to frontend directory
cd frontend

# Install frontend dependencies
npm install

# Run frontend Next.js production build check
npm run build

# Start Next.js development server (runs on http://localhost:3000)
npm run dev
```

Visit **`http://localhost:3000`** in your browser to start using DataSage AI!

---

## 📊 10 Required Benchmark Analytical Questions

DataSage AI includes a pre-packaged benchmark dataset (`sample_data/ecommerce_sales.csv`, 150 rows) and 10 benchmark analytical questions:

| # | Benchmark Question | Analytical Intent | Verified Status |
|---|-------------------|-------------------|-----------------|
| 1 | What is the total revenue and profit across all orders? | `simple_aggregation` | `VERIFIED` (100%) |
| 2 | Which region generated the most revenue? | `ranking` | `VERIFIED` (100%) |
| 3 | What were the top 3 products by profit in the Electronics category? | `ranking` | `VERIFIED` (100%) |
| 4 | Compare revenue across customer segments. | `group_comparison` | `VERIFIED` (100%) |
| 5 | What percentage of total revenue comes from Electronics? | `percentage_share` | `VERIFIED` (100%) |
| 6 | Show the trend in monthly revenue over time. | `time_trend` | `VERIFIED` (100%) |
| 7 | Which month grew fastest in revenue? | `growth_rate` | `VERIFIED` (100%) |
| 8 | What is the distribution of unit prices? | `distribution` | `VERIFIED` (100%) |
| 9 | Are there any unusual or outlier transactions in revenue? | `outlier_detection` | `VERIFIED` (100%) |
| 10 | Which region generated the highest average profit for Corporate customers? | `ranking` | `VERIFIED` (100%) |

*All 10 benchmark results are exported in `sample_outputs/benchmark_results.json` and viewable under the **"10 Q&A Benchmarks"** tab in the UI.*

---

## 🧪 Testing & Verification

The project includes unit and integration tests covering profiling, tool execution, Pydantic schema validation, post-execution verification checks, and end-to-end API routing.

To execute tests:

```bash
# Run backend tests
cd backend
.\venv\Scripts\python -m pytest tests

# Run frontend type checking & build validation
cd ../frontend
npm run build
```

---

## 🚀 Public Deployment Guide

### Deploy Backend to Render
1. Connect your GitHub repository to **Render**.
2. Select **Web Service** and choose `Python`.
3. Build Command: `pip install -r backend/requirements.txt`
4. Start Command: `cd backend && uvicorn app.main:app --host 0.0.0.0 --port $PORT`
5. Add Environment Variables:
   - `GEMINI_API_KEY`: Your Google Gemini API Key
   - `LLM_PROVIDER`: `gemini`
   - `FRONTEND_ORIGINS`: `https://your-frontend-app.vercel.app`

### Deploy Frontend to Vercel
1. Import the repository in **Vercel**.
2. Set Root Directory to `frontend`.
3. Environment Variable:
   - `NEXT_PUBLIC_API_BASE_URL`: `https://your-backend.onrender.com`
4. Click **Deploy**.

---

## 📐 Architecture & Engineering Tradeoffs

Detailed design choices and architectural trade-offs are documented in:
- [ARCHITECTURE.md](file:///c:/Users/HP/OneDrive/Documents/Desktop/New%20folder/docs/ARCHITECTURE.md)
- [TRADEOFFS.md](file:///c:/Users/HP/OneDrive/Documents/Desktop/New%20folder/docs/TRADEOFFS.md)

---

## 📄 License

MIT License © 2026 DataSage AI Team.
