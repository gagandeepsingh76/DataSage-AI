import json
import re
from typing import Dict, Any, List, Optional
from app.core.config import settings
from app.schemas.profile import DatasetOverview

class BaseLLMProvider:
    def generate_analysis_plan_json(self, question: str, profile: DatasetOverview, conversation_history: Optional[List[Dict[str, str]]] = None) -> str:
        raise NotImplementedError

class GeminiProvider(BaseLLMProvider):
    def __init__(self, api_key: str):
        self.api_key = api_key
        self._client = None
        if api_key:
            try:
                from google import genai
                self._client = genai.Client(api_key=api_key)
            except Exception as e:
                print(f"Warning: Failed to initialize Gemini client: {e}")

    def generate_analysis_plan_json(self, question: str, profile: DatasetOverview, conversation_history: Optional[List[Dict[str, str]]] = None) -> str:
        if not self._client:
            raise RuntimeError("Gemini API client is not initialized or API key is missing.")

        prompt = self._build_prompt(question, profile, conversation_history)
        
        try:
            # Use gemini-2.5-flash or gemini-1.5-flash
            response = self._client.models.generate_content(
                model='gemini-2.5-flash',
                contents=prompt
            )
            text = response.text
            # Extract JSON block if wrapped in markdown
            json_match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.DOTALL)
            if json_match:
                return json_match.group(1)
            return text
        except Exception as e:
            raise RuntimeError(f"Gemini API error: {str(e)}")

    def _build_prompt(self, question: str, profile: DatasetOverview, conversation_history: Optional[List[Dict[str, str]]]) -> str:
        columns_desc = []
        for col in profile.columns:
            columns_desc.append(f"- name: '{col.name}' | dtype: '{col.dtype}' | semantic: '{col.semantic_category}' | sample values: {col.sample_values[:3]}")
        
        history_str = ""
        if conversation_history:
            history_str = "\nPrevious Conversation:\n" + "\n".join([f"{msg['role']}: {msg['content']}" for msg in conversation_history[-4:]]) + "\n"

        return f"""You are DataSage AI, an expert agentic data research planner.
Your task is to analyze the user's natural language analytical question and output ONLY a valid JSON object matching the AnalysisPlan schema.

Dataset Metadata:
Filename: {profile.filename}
Row Count: {profile.row_count}
Columns:
{chr(10).join(columns_desc)}
{history_str}
User Question: "{question}"

Instructions:
1. Determine the analytical intent: "simple_aggregation", "ranking", "filtering", "group_comparison", "percentage_share", "time_trend", "growth_rate", "distribution", "outlier_detection", "multi_step".
2. Select target numeric column(s) for `metrics` (MUST EXACTLY MATCH dataset column names).
3. Select categorical/datetime column(s) for `dimensions` (MUST EXACTLY MATCH dataset column names).
4. Identify filters if specified (column, operator: "==", "!=", ">", ">=", "<", "<=", "contains", "in", value).
5. Choose aggregation: "sum", "mean", "median", "count", "count_distinct", "min", "max", "std".
6. Sort order: "descending", "ascending", or "none".
7. Limit: integer limit if asking for top N, bottom N, or sample rows.
8. Visualization: "bar" (for ranking/group comparisons), "line" (for time trend/growth), "histogram" (for distributions), "scatter" (for correlation), or "none".
9. reasoning_summary: Clear single-sentence explanation of what calculation is planned.

Return ONLY the raw JSON object with NO markdown formatting around it if possible, or standard json code block.

JSON Schema:
{{
  "intent": "ranking",
  "metrics": ["revenue"],
  "dimensions": ["region"],
  "filters": [],
  "aggregation": "sum",
  "sort": "descending",
  "limit": 5,
  "time_column": null,
  "time_grain": null,
  "secondary_metrics": [],
  "visualization": "bar",
  "reasoning_summary": "Calculate total revenue grouped by region sorted descending."
}}
"""

class HeuristicPlannerProvider(BaseLLMProvider):
    """Deterministic fallback planner using keyword matching against dataset schema."""
    def generate_analysis_plan_json(self, question: str, profile: DatasetOverview, conversation_history: Optional[List[Dict[str, str]]] = None) -> str:
        q_lower = question.lower()
        
        # Identify columns
        numeric_cols = [c.name for c in profile.columns if c.semantic_category in ["numeric", "currency", "percentage"]]
        cat_cols = [c.name for c in profile.columns if c.semantic_category in ["categorical", "identifier", "boolean"]]
        date_cols = [c.name for c in profile.columns if c.semantic_category == "datetime"]

        # Match metrics
        matched_metrics = []
        for c in profile.columns:
            if c.name.lower() in q_lower or c.normalized_name in q_lower:
                if c.semantic_category in ["numeric", "currency", "percentage"]:
                    matched_metrics.append(c.name)

        if not matched_metrics and numeric_cols:
            # Default to first numeric/currency column if available
            for preferred in ["revenue", "profit", "sales", "amount", "cost", "units", "price"]:
                found = [c for c in numeric_cols if preferred in c.lower()]
                if found:
                    matched_metrics = [found[0]]
                    break
            if not matched_metrics:
                matched_metrics = [numeric_cols[0]]

        # Match dimensions
        matched_dims = []
        for c in profile.columns:
            if c.name.lower() in q_lower or c.normalized_name in q_lower:
                if c.semantic_category in ["categorical", "identifier", "datetime"]:
                    matched_dims.append(c.name)

        if not matched_dims and cat_cols:
            for preferred in ["region", "category", "product", "segment", "country", "type", "state", "city", "department"]:
                found = [c for c in cat_cols if preferred in c.lower()]
                if found:
                    matched_dims = [found[0]]
                    break

        # Match intent
        intent = "simple_aggregation"
        sort_order = "descending"
        viz = "none"
        limit = None
        time_col = date_cols[0] if date_cols else None
        time_grain = None

        if any(w in q_lower for w in ["top", "highest", "best", "most", "largest", "bottom", "lowest", "rank"]):
            intent = "ranking"
            viz = "bar"
            # Limit check
            match_n = re.search(r"\b(top|bottom)\s+(\d+)\b", q_lower)
            if match_n:
                limit = int(match_n.group(2))
            else:
                limit = 5
            if any(w in q_lower for w in ["bottom", "lowest", "least"]):
                sort_order = "ascending"

        elif any(w in q_lower for w in ["trend", "over time", "monthly", "quarterly", "daily", "yearly", "by date", "by month"]):
            intent = "time_trend"
            viz = "line"
            if date_cols:
                matched_dims = [date_cols[0]]
                time_col = date_cols[0]
                if "monthly" in q_lower or "month" in q_lower:
                    time_grain = "month"
                elif "quarterly" in q_lower or "quarter" in q_lower:
                    time_grain = "quarter"
                elif "yearly" in q_lower or "year" in q_lower:
                    time_grain = "year"
                else:
                    time_grain = "month"

        elif any(w in q_lower for w in ["growth", "increase", "decline", "change", "grew"]):
            intent = "growth_rate"
            viz = "line"
            if date_cols:
                matched_dims = [date_cols[0]]
                time_col = date_cols[0]
                time_grain = "month"

        elif any(w in q_lower for w in ["percent", "percentage", "share", "proportion", "ratio"]):
            intent = "percentage_share"
            viz = "pie" if len(matched_dims) > 0 else "bar"

        elif any(w in q_lower for w in ["outlier", "anomaly", "unusual", "extreme"]):
            intent = "outlier_detection"
            viz = "scatter"

        elif any(w in q_lower for w in ["distribution", "histogram"]):
            intent = "distribution"
            viz = "histogram"

        elif len(matched_dims) > 0:
            intent = "group_comparison"
            viz = "bar"

        # Match aggregation function
        agg = "sum"
        if any(w in q_lower for w in ["average", "avg", "mean"]):
            agg = "mean"
        elif "median" in q_lower:
            agg = "median"
        elif any(w in q_lower for w in ["count", "how many", "number of"]):
            agg = "count"
        elif any(w in q_lower for w in ["minimum", "min", "lowest value"]):
            agg = "min"
        elif any(w in q_lower for w in ["maximum", "max", "highest value"]):
            agg = "max"

        plan_dict = {
            "intent": intent,
            "metrics": matched_metrics,
            "dimensions": matched_dims,
            "filters": [],
            "aggregation": agg,
            "sort": sort_order,
            "limit": limit,
            "time_column": time_col,
            "time_grain": time_grain,
            "secondary_metrics": [],
            "visualization": viz,
            "reasoning_summary": f"Heuristic analysis plan created for query: intent '{intent}', aggregating '{matched_metrics}' over '{matched_dims}'."
        }
        return json.dumps(plan_dict)

def get_llm_provider() -> BaseLLMProvider:
    if settings.GEMINI_API_KEY and settings.LLM_PROVIDER.lower() == "gemini":
        try:
            return GeminiProvider(settings.GEMINI_API_KEY)
        except Exception as e:
            print(f"Fallback to Heuristic Planner due to Gemini init error: {e}")
    return HeuristicPlannerProvider()
