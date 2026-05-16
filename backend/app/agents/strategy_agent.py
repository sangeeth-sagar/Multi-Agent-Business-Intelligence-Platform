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


class StrategyAgent(BaseAgent):
    """Formulates GTM strategy, positioning, pricing, and growth experiments.

    Consumes user prompt, memory context, and research findings to
    generate a comprehensive strategic plan.
    """

    def __init__(self):
        super().__init__("StrategyAgent")

    def run(self, state: PlanState) -> PlanState:
        """Execute strategy formulation and populate strategy_output in state.

        Args:
            state: Current workflow state with user_prompt, memory_context,
            and research_findings.

        Returns:
            Updated PlanState with strategy_output containing gtm_strategy,
            positioning, pricing_strategy, and growth_experiments.
        """
        job_id = state["job_id"]
        user_prompt = state["user_prompt"]
        memory_context = state.get("memory_context", [])
        research_findings = state.get("research_findings", {})

        self._log(state, "Starting strategy formulation")
        publish_log(job_id, json.dumps({"type": "log", "text": "[StrategyAgent] Formulating GTM strategy..."}))

        memory_context_text = ""
        if memory_context:
            memory_context_text = "\n\n## Past Similar Plans (for reference):\n"
            for i, ctx in enumerate(memory_context[:2]):
                memory_context_text += f"\n### Reference {i+1}:\n{ctx[:500]}...\n"

        research_text = json.dumps(research_findings, indent=2) if research_findings else "No research data available"

        strategy_prompt = f"""
You are a senior strategy consultant. Create a comprehensive business strategy based on:

## User Request
{user_prompt}

{memory_context_text}

## Research Findings
{research_text}

Generate a detailed strategy covering:

1. **GTM Strategy** (Go-to-Market)
   - Target segments
   - Channel strategy
   - Pricing model

2. **Positioning**
   - Unique value proposition
   - Key differentiators
   - Messaging framework

3. **Pricing Strategy**
   - Pricing tiers
   - Value-based pricing rationale
   - Competitive pricing analysis

4. **Growth Experiments**
   - 3-5 hypothesis-driven experiments
   - Success metrics for each

Return a JSON object with keys: gtm_strategy, positioning, pricing_strategy, growth_experiments
"""

        with tracer.trace(self.name, job_id, "strategy") as ctx:
            llm = get_llm("strategy")
            response = llm.invoke(strategy_prompt)

            ctx.input_tokens = len(strategy_prompt) // 4
            ctx.output_tokens = len(response.content) // 4
            token_tracker.add(self.name, ctx.input_tokens, ctx.output_tokens)

            try:
                strategy_output = json.loads(_clean_json(response.content))
            except Exception as e:
                self._log_error(state, "Failed to parse strategy JSON", e)
                strategy_output = {
                    "gtm_strategy": response.content,
                    "positioning": {},
                    "pricing_strategy": {},
                    "growth_experiments": []
                }

        state["strategy_output"] = strategy_output
        self._log(state, "Strategy formulation completed")
        publish_log(job_id, json.dumps({"type": "log", "text": "[StrategyAgent] Strategy completed"}))

        return state