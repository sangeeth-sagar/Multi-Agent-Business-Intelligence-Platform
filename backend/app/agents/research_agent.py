import json
import re
import structlog

from app.agents.base import BaseAgent, PlanState
from app.llm_router import get_llm
from app.config import get_settings
from app.observability import tracer, token_tracker
from app.utils.pubsub import publish_log

logger = structlog.get_logger()


def _clean_json(text: str) -> str:
    """Strip markdown code fences Gemini wraps around JSON responses."""
    text = text.strip()
    text = re.sub(r'^```(?:json)?\s*', '', text)
    text = re.sub(r'\s*```$', '', text)
    return text.strip()


class ResearchAgent(BaseAgent):
    """Gathers competitor data, market signals, and pricing benchmarks.

    Uses Tavily as primary search source with DuckDuckGo as fallback.
    Summarises findings into structured JSON for downstream agents.
    """

    def __init__(self):
        super().__init__("ResearchAgent")
        self._tavily_client = None

    def _get_tavily_client(self):
        settings = get_settings()
        if self._tavily_client is None and settings.tavily_api_key:
            try:
                from tavily import TavilyClient
                self._tavily_client = TavilyClient(api_key=settings.tavily_api_key)
            except Exception as e:
                logger.warning("tavily_init_failed", error=str(e))
                self._tavily_client = False
        return self._tavily_client if self._tavily_client else None

    def _search_tavily(self, query: str) -> list[dict]:
        client = self._get_tavily_client()
        if not client:
            return []

        try:
            results = client.search(query=query, max_results=5)
            return results.get("results", [])
        except Exception as e:
            logger.warning("tavily_search_failed", query=query, error=str(e))
            return []

    def _search_fallback(self, query: str) -> list[dict]:
        try:
            from duckduckgo_search import DDGS
            ddgs = DDGS()
            results = ddgs.text(query, max_results=5)
            return [{"title": r.get("title", ""), "content": r.get("body", ""), "url": r.get("href", "")} for r in results]
        except Exception as e:
            logger.warning("duckduckgo_search_failed", query=query, error=str(e))
            return []

    def run(self, state: PlanState) -> PlanState:
        """Execute web research and populate research_findings in state.

        Args:
            state: Current workflow state containing user_prompt and goals.

        Returns:
            Updated PlanState with research_findings populated.
        """
        job_id = state["job_id"]
        user_prompt = state["user_prompt"]

        self._log(state, "Starting research phase")
        publish_log(job_id, json.dumps({"type": "log", "text": "[ResearchAgent] Starting research..."}))

        queries = self._generate_research_queries(user_prompt)

        all_results = {
            "competitor_data": [],
            "market_signals": [],
            "pricing_benchmarks": []
        }

        for query in queries:
            publish_log(job_id, json.dumps({"type": "log", "text": f"[ResearchAgent] Searching: {query}"}))

            results = self._search_tavily(query)
            if not results:
                results = self._search_fallback(query)

            if "competitor" in query.lower():
                all_results["competitor_data"].extend(results)
            elif "pricing" in query.lower():
                all_results["pricing_benchmarks"].extend(results)
            else:
                all_results["market_signals"].extend(results)

            self._log(state, f"Found {len(results)} results for: {query}")

        with tracer.trace(self.name, job_id, "research") as ctx:
            llm = get_llm("extraction")
            summary_prompt = f"""
Based on the following research results, provide a structured summary:

Competitor Data:
{all_results['competitor_data']}

Market Signals:
{all_results['market_signals']}

Pricing Benchmarks:
{all_results['pricing_benchmarks']}

Provide a JSON summary with keys: competitors, market_trends, pricing_insights
"""
            response = llm.invoke(summary_prompt)
            ctx.input_tokens = len(summary_prompt) // 4
            ctx.output_tokens = len(response.content) // 4
            token_tracker.add(self.name, ctx.input_tokens, ctx.output_tokens)

            try:
                state["research_findings"] = json.loads(_clean_json(response.content))
            except Exception:
                state["research_findings"] = all_results

        self._log(state, "Research phase completed")
        publish_log(job_id, json.dumps({"type": "log", "text": "[ResearchAgent] Research completed"}))

        return state

    def _generate_research_queries(self, user_prompt: str) -> list[str]:
        llm = get_llm("extraction")
        prompt = f"""
Generate 3-5 research queries based on this business prompt: {user_prompt}

Return ONLY a JSON array of strings, nothing else.
"""
        try:
            response = llm.invoke(prompt)
            queries = json.loads(_clean_json(response.content))
            if isinstance(queries, list):
                return queries[:5]
        except Exception:
            pass

        return [
            f"competitors to {user_prompt[:50]}",
            f"market trends for {user_prompt[:50]}",
            f"pricing strategy {user_prompt[:50]}"
        ]