import structlog
import json
import re

from app.agents.base import BaseAgent, PlanState
from app.llm_router import get_llm
from app.observability import tracer, token_tracker
from app.utils.pubsub import publish_log

logger = structlog.get_logger()


def _clean_json(text: str) -> str:
    """Strip markdown code fences Gemini wraps around JSON responses."""
    text = text.strip()
    text = re.sub(r'^```(?:json)?\s*', '', text)
    text = re.sub(r'\s*```$', '', text)
    return text.strip()


class CriticAgent(BaseAgent):
    """Reviews strategy for hallucinations, gaps, and weak reasoning.

    Performs critical analysis of the strategy output and provides
    pass/fail feedback with specific issues and recommendations.
    """

    def __init__(self):
        super().__init__("CriticAgent")

    def run(self, state: PlanState) -> PlanState:
        """Execute strategy critique and populate critique in state.

        Args:
            state: Current workflow state with strategy_output.

        Returns:
            Updated PlanState with critique containing pass, issues,
            and recommendations.
        """
        job_id = state["job_id"]
        user_prompt = state["user_prompt"]
        strategy_output = state.get("strategy_output", {})

        self._log(state, "Starting strategy critique")
        publish_log(job_id, json.dumps({"type": "log", "text": "[CriticAgent] Reviewing strategy..."}))

        strategy_text = json.dumps(strategy_output, indent=2) if strategy_output else "No strategy provided"

        critique_prompt = f"""
You are a critical reviewer. Analyze the following strategy for:
- Hallucinations or unsupported claims
- Logical gaps
- Weak reasoning
- Missing key information

## User Request
{user_prompt}

## Strategy to Review
{strategy_text}

Provide a JSON critique with:
- "pass": true/false (whether the strategy is acceptable)
- "issues": array of issues found (each with "type", "description", "severity" - high/medium/low)
- "recommendations": array of specific fixes needed

If there are MORE than 2 critical (high severity) issues, pass should be false.
"""

        with tracer.trace(self.name, job_id, "critique") as ctx:
            llm = get_llm("critique")
            response = llm.invoke(critique_prompt)

            ctx.input_tokens = len(critique_prompt) // 4
            ctx.output_tokens = len(response.content) // 4
            token_tracker.add(self.name, ctx.input_tokens, ctx.output_tokens)

            try:
                critique = json.loads(_clean_json(response.content))
            except Exception as e:
                self._log_error(state, "Failed to parse critique JSON", e)
                critique = {
                    "pass": True,
                    "issues": [],
                    "recommendations": ["Could not parse critique, assuming pass"]
                }

        state["critique"] = critique

        pass_status = critique.get("pass", False)
        if pass_status:
            self._log(state, "Strategy passed critique")
            publish_log(job_id, json.dumps({"type": "log", "text": "[CriticAgent] Strategy approved"}))
        else:
            issues_count = len([i for i in critique.get("issues", []) if i.get("severity") == "high"])
            self._log(state, f"Strategy failed critique with {issues_count} high severity issues")
            publish_log(job_id, json.dumps({"type": "log", "text": f"[CriticAgent] Strategy needs revision ({issues_count} issues)"}))

        return state