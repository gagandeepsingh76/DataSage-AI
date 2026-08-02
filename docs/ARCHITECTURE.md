# DataSage AI — Technical Architecture Specification

DataSage AI is designed as a production-grade, auditable agentic data research analyst engine for CSV and Excel datasets.

---

## 1. System Pipeline Overview

Unlike traditional "Chat-with-CSV" systems that send raw data or prompt an LLM to guess numerical answers, DataSage AI enforces a deterministic pipeline:

$$\text{User Query} \longrightarrow \text{LLM Planner} \longrightarrow \text{Plan Validator} \longrightarrow \text{Pandas Engine} \longrightarrow \text{Verification Engine} \longrightarrow \text{Grounded Answer}$$

```mermaid
flowchart TD
    A[User Uploads CSV/XLSX File] --> B[Dataset Profiler & Semantic Schema Engine]
    B --> C[Data Quality Insights Generator]
    C --> D[User Asks Natural Language Question]
    D --> E[LLM Provider - Gemini API / Fallback]
    E --> F[Pydantic Structured AnalysisPlan]
    F --> G[Plan Validator & Column Repair Engine]
    G --> H[Deterministic Pandas Tool Engine]
    H --> I[Evidence Data Table & Aggregations]
    I --> J[Post-Execution Verification Engine]
    J --> K[Grounded Answer Synthesizer]
    J --> L[Recharts Visualization Builder]
    K --> M[Auditable Answer Card & Interactive UI]
    L --> M
```

---

## 2. Component Breakdown

### A. Dataset Profiler (`backend/app/services/profiler.py`)
- **Ingestion**: Supports `.csv`, `.xlsx`, and `.xls` formats.
- **Normalizer**: Sanitizes column headers and handles duplicate names by appending suffix counters (`col_1`, `col_2`).
- **Semantic Schema Inference**: Uses deterministic heuristics and data inspection to categorize every column into:
  - `identifier` (e.g. `order_id`, `sku`, `sku_code`)
  - `datetime` (parsed timestamp strings or dates)
  - `currency` (column names with `price`, `revenue`, `cost`, `profit`, `$`)
  - `percentage` (rates, ratios, formatted string `%`)
  - `numeric` (integers, floats)
  - `boolean` (True/False, 1/0, Yes/No)
  - `categorical` (string columns with low cardinality)
  - `free_text` (unstructured string descriptions)

### B. AI Analysis Planner (`backend/app/agents/planner.py` & `providers.py`)
- **Provider Abstraction**: Abstract `BaseLLMProvider` interface decoupling business logic from any specific LLM provider.
- **Primary Provider**: `GeminiProvider` utilizing Google Gemini API.
- **Fallback Provider**: `HeuristicPlannerProvider` providing deterministic rule-based keyword matching when offline or missing API keys.
- **Structured Output**: Strictly enforces Pydantic `AnalysisPlan` schema:
  - `intent`: `simple_aggregation`, `ranking`, `filtering`, `group_comparison`, `percentage_share`, `time_trend`, `growth_rate`, `distribution`, `outlier_detection`, `multi_step`.
  - `metrics`: Target numeric column(s).
  - `dimensions`: Grouping column(s).
  - `filters`: Explicit list of filter rules (`FilterSpec`: column, operator, value).
  - `aggregation`: `sum`, `mean`, `median`, `count`, `count_distinct`, `min`, `max`, `std`.
  - `sort` & `limit`: `descending`/`ascending` ordering and top/bottom N limits.

### C. Deterministic Pandas Engine (`backend/app/tools/pandas_engine.py`)
- **Safe Execution**: Completely avoids unsafe `eval()` or `exec()` of arbitrary Python code.
- **Primitives**: Standardized Pandas operations:
  - `filter_rows()`
  - `group_and_aggregate()`
  - `top_n()` / `bottom_n()`
  - `calculate_share()`
  - `calculate_growth()`
  - `detect_outliers()` (IQR 1.5x method)
  - `time_series_aggregate()`

### D. Deterministic Verification Engine (`backend/app/services/grounding.py`)
- Executes post-computation checks:
  1. **Non-Empty Computation**: Confirms output rows exist.
  2. **Filter Match**: Verifies filter matched non-zero dataset rows.
  3. **Numeric Finiteness**: Guarantees no `NaN` or `Infinity` values.
  4. **Schema Grounding**: Confirms columns used exist in dataset.
  5. **Percentage Boundary**: Confirms share percentages remain within 0% to 100%.
- Generates verification status: `VERIFIED`, `PARTIALLY_VERIFIED`, `INSUFFICIENT_DATA`, `INVALID_QUESTION`.

### E. Grounded Answer & UI (`frontend/`)
- Natural-language response generated strictly from `evidence.data`.
- Recharts visualizations mapped from `VisualizationSpec`.
- Full collapsible audit log showing step-by-step computational reasoning.
