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


class PlannerAgent(BaseAgent):
    """Converts approved strategy into week-by-week execution plan.

    Takes strategy output and critic feedback to generate a detailed
    8-week task list with owners, priorities, and success metrics.
    """

    def __init__(self):
        super().__init__("PlannerAgent")

    def run(self, state: PlanState) -> PlanState:
        """Execute planning and populate execution_plan in state.

        Args:
            state: Current workflow state with strategy_output and critique.

        Returns:
            Updated PlanState with execution_plan containing weekly tasks.
        """
        job_id = state["job_id"]
        strategy_output = state.get("strategy_output", {})
        critique = state.get("critique", {})

        self._log(state, "Starting execution planning")

        strategy_text = json.dumps(strategy_output, indent=2) if strategy_output else "No strategy provided"
        critique_text = json.dumps(critique.get("recommendations", []), indent=2) if critique.get("recommendations") else "No critiques"

        planning_prompt = f"""
You are a project planner. Convert the approved strategy into a detailed week-by-week execution plan.

## Strategy
{strategy_text}

## Critic Feedback (address these in the plan)
{critique_text}

Generate a JSON array of tasks, each with:
- "week": integer (1-8)
- "task": string (description)
- "owner": string (e.g., "Marketing", "Engineering", "Sales", "Product")
- "priority": string ("high", "medium", "low")
- "success_metric": string (measurable outcome)

Return ONLY a JSON array, nothing else. Example:
[
  {{"week": 1, "task": "Finalize positioning document", "owner": "Marketing", "priority": "high", "success_metric": "Document approved by leadership"}},
  {{"week": 1, "task": "Set up analytics tracking", "owner": "Engineering", "priority": "high", "success_metric": "UTM parameters configured"}}
]
"""

        with tracer.trace(self.name, job_id, "planning") as ctx:
            llm = get_llm("planning")
            response = llm.invoke(planning_prompt)

            ctx.input_tokens = len(planning_prompt) // 4
            ctx.output_tokens = len(response.content) // 4
            token_tracker.add(self.name, ctx.input_tokens, ctx.output_tokens)

            try:
                execution_plan = json.loads(_clean_json(response.content))
                if not isinstance(execution_plan, list):
                    execution_plan = []
            except Exception as e:
                self._log_error(state, "Failed to parse execution plan JSON", e)
                execution_plan = []

        state["execution_plan"] = execution_plan
        self._log(state, f"Created {len(execution_plan)} tasks in execution plan")

        return state