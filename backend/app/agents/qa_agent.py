import json
import structlog

from app.agents.base import BaseAgent, PlanState
from app.observability import tracer, token_tracker

logger = structlog.get_logger()

REQUIRED_SECTIONS = [
    "gtm_strategy",
    "competitor_analysis",
    "pricing_strategy",
    "content_plan",
    "growth_experiments",
    "execution_plan",
]


class QAAgent(BaseAgent):
    """Validates that all required business plan sections are present.

    Checks for GTM strategy, competitor analysis, pricing strategy,
    content plan, growth experiments, and execution plan.
    """

    def __init__(self):
        super().__init__("QAAgent")

    def run(self, state: PlanState) -> PlanState:
        """Execute QA validation and populate qa_score in state.

        Args:
            state: Current workflow state with strategy_output,
            execution_plan, and structured_json.

        Returns:
            Updated PlanState with qa_score reflecting section completeness.
        """
        job_id = state["job_id"]

        self._log(state, "Starting QA validation")

        with tracer.trace(self.name, job_id, "qa") as ctx:
            strategy_output = state.get("strategy_output", {})
            execution_plan = state.get("execution_plan", [])

            present_sections = []
            missing_sections = []

            for section in REQUIRED_SECTIONS:
                if section == "execution_plan":
                    val = execution_plan and len(execution_plan) > 0
                elif section in ("competitor_analysis", "content_plan"):
                    val = bool(state.get("structured_json", {}).get(section))
                else:
                    val = section in strategy_output and bool(strategy_output[section])

                (present_sections if val else missing_sections).append(section)

            qa_score = len(present_sections) / len(REQUIRED_SECTIONS) if REQUIRED_SECTIONS else 0.0
            state["qa_score"] = qa_score

            ctx.input_tokens = len(json.dumps(strategy_output)) // 4
            ctx.output_tokens = 100

        if missing_sections:
            self._log(state, f"Missing sections: {', '.join(missing_sections)}")
            for section in missing_sections:
                self._log(state, f"  - {section}")
        else:
            self._log(state, f"All required sections present. QA Score: {qa_score*100:.0f}%")

        return state