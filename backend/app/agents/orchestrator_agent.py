import json
import re as _re
import structlog

from app.agents.base import BaseAgent, PlanState
from app.llm_router import get_llm
from app.observability import tracer, token_tracker

logger = structlog.get_logger()


def _clean_json(text: str) -> str:
    """Strip markdown code fences Gemini wraps around JSON responses."""
    text = text.strip()
    text = _re.sub(r'^```(?:json)?\s*', '', text)
    text = _re.sub(r'\s*```$', '', text)
    return text.strip()


class OrchestratorAgent(BaseAgent):
    """Parses user prompt into structured business metadata.

    Extracts company name, product description, target audience,
    goals, and constraints from the raw user input using an LLM.
    """

    def __init__(self):
        super().__init__("OrchestratorAgent")

    def run(self, state: PlanState) -> PlanState:
        """Execute prompt parsing and populate extracted metadata in state.

        Args:
            state: Current workflow state containing user_prompt.

        Returns:
            Updated PlanState with company, product, target_audience,
            goals, and constraints populated.
        """
        job_id = state["job_id"]
        user_prompt = state["user_prompt"]

        self._log(state, "Starting orchestration - parsing user prompt")

        extraction_prompt = f"""
Extract structured information from this business description:

"{user_prompt}"

Return a JSON object with these keys:
- "company": company name (or "Unknown" if not mentioned)
- "product": product/service description
- "target_audience": who is this for
- "goals": array of strings (business objectives)
- "constraints": array of strings (limitations or requirements)

Return ONLY valid JSON, no explanation.
"""

        with tracer.trace(self.name, job_id, "orchestration") as ctx:
            llm = get_llm("extraction")
            response = llm.invoke(extraction_prompt)

            ctx.input_tokens = len(extraction_prompt) // 4
            ctx.output_tokens = len(response.content) // 4
            token_tracker.add(self.name, ctx.input_tokens, ctx.output_tokens)

            try:
                parsed = json.loads(_clean_json(response.content))
                state["company"] = parsed.get("company", "Unknown")
                state["product"] = parsed.get("product", "")
                state["target_audience"] = parsed.get("target_audience", "")
                state["goals"] = parsed.get("goals", [])
                state["constraints"] = parsed.get("constraints", [])
                self._log(state, f"Parsed: company={state.get('company')}, goals={len(state.get('goals', []))}")
            except Exception as e:
                self._log_error(state, "Failed to parse structured metadata", e)
                state["company"] = "Unknown"
                state["product"] = ""
                state["target_audience"] = ""
                state["goals"] = []
                state["constraints"] = []
                self._log(state, "Using safe defaults due to parse failure")

        self._log(state, "Orchestration completed")

        return state