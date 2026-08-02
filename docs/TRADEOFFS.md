# DataSage AI — Engineering Tradeoffs & Design Decisions

This document details key architectural tradeoffs evaluated during the design and implementation of DataSage AI for the 24-hour Junior AI Research Associate Challenge.

---

## 1. Structured Operations vs. Arbitrary Python Code Execution

### Decision
Use predefined, strictly typed Pandas tool primitives governed by a Pydantic `AnalysisPlan` rather than generating and executing arbitrary Python code strings with `exec()` or `eval()`.

### Tradeoffs
- **Pros**:
  - **100% Security**: Prevents Remote Code Execution (RCE) vulnerabilities and file system escape.
  - **Deterministic Reproducibility**: Prevents LLM code syntax errors, undefined variable reference bugs, or infinite loops.
  - **Auditable Intent**: Standardized JSON plans can be inspected, logged, and edited by users.
- **Cons**:
  - Less flexible for rare, highly custom mathematical operations not covered by tool primitives.

---

## 2. In-Memory Session Storage vs. Persistent Database Infrastructure

### Decision
Store dataset sessions in memory / temporary server-side storage isolated behind a clean `DatasetStorage` repository abstraction.

### Tradeoffs
- **Pros**:
  - **Deployment Simplicity**: Zero external database dependency required for running local demos or Render deployments.
  - **Performance**: High-speed memory lookups without database roundtrip latency.
- **Cons**:
  - Session state resets if backend server restarts.
- **Future Expansion**: The `DatasetStorage` interface allows seamless swap to PostgreSQL / Supabase for persistent analytical query history when required.

---

## 3. LLM Reasoning vs. Deterministic Arithmetic Calculation

### Decision
The LLM is responsible ONLY for semantic reasoning (interpreting question intent, selecting columns, choosing aggregation logic). Python / Pandas performs 100% of arithmetic calculations.

### Tradeoffs
- **Pros**:
  - **Zero Numerical Hallucinations**: Eliminates LLM math errors.
  - **Verifiable Output**: Output numbers are directly traceable to raw CSV rows.
- **Cons**:
  - Requires writing robust plan-to-code execution logic for all analytical intents.

---

## 4. Multi-Provider Fallback vs. Single LLM Lock-In

### Decision
Create a `BaseLLMProvider` abstraction with primary `GeminiProvider` and a zero-dependency `HeuristicPlannerProvider` fallback.

### Tradeoffs
- **Pros**:
  - System continues operating smoothly even if API keys are missing, offline, or quota is exhausted.
  - Enables zero-cost offline demonstrations and continuous unit testing.
- **Cons**:
  - Heuristic planner relies on keyword matching for complex multi-intent questions.

---

## 5. Free Hosting Constraints (Render & Vercel)

### Decision
Optimize backend for light memory footprint (< 500 MB) suitable for Render free instances.

### Tradeoffs
- **Pros**:
  - Can be deployed for free publicly.
- **Cons**:
  - Render free tiers experience cold-start delays after inactivity. Handled gracefully on frontend with explicit connection status pills.
