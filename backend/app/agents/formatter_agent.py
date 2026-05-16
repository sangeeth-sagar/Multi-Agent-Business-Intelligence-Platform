import json
import re
import structlog
from app.agents.base import BaseAgent, PlanState


def _clean_json(text: str) -> str:
    """Strip markdown code fences Gemini wraps around JSON responses."""
    text = text.strip()
    text = re.sub(r'^```(?:json)?\s*', '', text)
    text = re.sub(r'\s*```$', '', text)
    return text.strip()
from app.llm_router import get_llm
from app.observability import tracer, token_tracker

logger = structlog.get_logger()


class FormatterAgent(BaseAgent):
    """Formats final workflow output into structured JSON and Markdown.

    Consumes strategy_output, execution_plan, research_findings, and
    qa_score from state and produces structured_json and markdown_output.
    """

    def __init__(self):
        super().__init__("FormatterAgent")

    def run(self, state: PlanState) -> PlanState:
        """Execute formatting and populate structured_json and markdown_output.

        Args:
            state: Current workflow state with all upstream agent outputs.

        Returns:
            Updated PlanState with structured_json and markdown_output set.
        """
        job_id = state["job_id"]
        strategy_output = state.get("strategy_output", {})
        execution_plan = state.get("execution_plan", [])
        research_findings = state.get("research_findings", {})
        qa_score = state.get("qa_score", 0.0)

        self._log(state, "Starting output formatting")

        prompt = f"""
Generate the final business plan document.

Based on:
- Strategy: {json.dumps(strategy_output)[:500]}
- Execution Plan: {json.dumps(execution_plan)[:500]}
- Research: {json.dumps(research_findings)[:300]}
- QA Score: {qa_score}

Return a JSON object with this structure:
{{
  "title": "Business Plan for [Company]",
  "company": "extracted or inferred company name",
  "gtm_strategy": "Go-to-market strategy description",
  "competitor_analysis": "Competitor landscape summary",
  "pricing_strategy": "Pricing approach",
  "content_plan": "Content and messaging plan",
  "growth_experiments": ["experiment 1", "experiment 2"],
  "execution_plan": [],
  "qa_score": 0.0,
  "timeline": "8-week timeline summary"
}}
"""

        with tracer.trace(self.name, job_id, "formatting") as ctx:
            llm = get_llm("formatter")
            response = llm.invoke(prompt)

            ctx.input_tokens = len(prompt) // 4
            ctx.output_tokens = len(response.content) // 4
            token_tracker.add(self.name, ctx.input_tokens, ctx.output_tokens)

            try:
                structured_json = json.loads(_clean_json(response.content))
            except Exception:
                structured_json = {
                    "title": "Business Plan",
                    "company": state.get("company", "Unknown"),
                    "gtm_strategy": strategy_output.get("gtm_strategy", ""),
                    "competitor_analysis": str(research_findings.get("competitor_data", [])),
                    "pricing_strategy": strategy_output.get("pricing_strategy", ""),
                    "content_plan": strategy_output.get("positioning", ""),
                    "growth_experiments": strategy_output.get("growth_experiments", []),
                    "execution_plan": execution_plan,
                    "qa_score": qa_score,
                    "timeline": "8-week execution timeline"
                }

        parts = [
            f"# {structured_json.get('title', 'Business Plan')}",
            f"\n## Company: {structured_json.get('company', 'Unknown')}",
            f"\n## GTM Strategy\n{structured_json.get('gtm_strategy', 'N/A')}",
            f"\n## Competitor Analysis\n{structured_json.get('competitor_analysis', 'N/A')}",
            f"\n## Pricing Strategy\n{structured_json.get('pricing_strategy', 'N/A')}",
            f"\n## Content Plan\n{structured_json.get('content_plan', 'N/A')}",
            f"\n## Growth Experiments\n" + "\n".join(f"- {e}" for e in structured_json.get("growth_experiments", [])),
            f"\n## Execution Plan\n" + "\n".join(
                f"- **Week {t.get('week','?')}**: {t.get('task','')} (Owner: {t.get('owner','')}, Priority: {t.get('priority','')})"
                for t in structured_json.get("execution_plan", [])
            ),
            f"\n## QA Score\n{structured_json.get('qa_score', 0) * 100:.0f}%",
            f"\n## Timeline\n{structured_json.get('timeline', '8 weeks')}",
        ]

        state["structured_json"] = structured_json
        state["markdown_output"] = "\n".join(parts)
        self._log(state, "Formatting completed")
        return state