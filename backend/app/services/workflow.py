import json
import time
from langgraph.graph import StateGraph, END

from app.agents.base import PlanState
from app.agents.memory_agent import MemoryAgent
from app.agents.research_agent import ResearchAgent
from app.agents.strategy_agent import StrategyAgent
from app.agents.critic_agent import CriticAgent
from app.agents.planner_agent import PlannerAgent
from app.agents.qa_agent import QAAgent
from app.agents.orchestrator_agent import OrchestratorAgent
from app.agents.formatter_agent import FormatterAgent
from app.llm_router import get_llm
from app.config import get_settings
settings = get_settings()
from app.utils.pubsub import publish_log
from app.observability.tracer import token_tracker


def _orchestrator(state: PlanState) -> PlanState:
    job_id = state["job_id"]
    publish_log(job_id, json.dumps({"type": "trace", "agent": "OrchestratorAgent", "status": "started", "timestamp": ""}))
    agent = OrchestratorAgent()
    _t0 = time.perf_counter()
    result = agent.run(state)
    _elapsed = int((time.perf_counter() - _t0) * 1000)
    publish_log(job_id, json.dumps({"type": "trace", "agent": "OrchestratorAgent", "status": "completed", "latency_ms": _elapsed, "timestamp": ""}))
    if token_tracker.get_cost() > settings.cost_limit_usd:
        raise Exception(f"Cost limit exceeded after OrchestratorAgent")
    return result


def _memory_retrieve(state: PlanState) -> PlanState:
    job_id = state["job_id"]
    publish_log(job_id, json.dumps({"type": "trace", "agent": "MemoryAgent", "status": "started", "timestamp": ""}))
    agent = MemoryAgent()
    _t0 = time.perf_counter()
    result = agent.run(state)
    _elapsed = int((time.perf_counter() - _t0) * 1000)
    publish_log(job_id, json.dumps({"type": "trace", "agent": "MemoryAgent", "status": "completed", "latency_ms": _elapsed, "timestamp": ""}))
    if token_tracker.get_cost() > settings.cost_limit_usd:
        raise Exception(f"Cost limit exceeded after MemoryAgent")
    return result


def _research(state: PlanState) -> PlanState:
    job_id = state["job_id"]
    publish_log(job_id, json.dumps({"type": "trace", "agent": "ResearchAgent", "status": "started", "timestamp": ""}))
    agent = ResearchAgent()
    _t0 = time.perf_counter()
    result = agent.run(state)
    _elapsed = int((time.perf_counter() - _t0) * 1000)
    publish_log(job_id, json.dumps({"type": "trace", "agent": "ResearchAgent", "status": "completed", "latency_ms": _elapsed, "timestamp": ""}))
    if token_tracker.get_cost() > settings.cost_limit_usd:
        raise Exception(f"Cost limit exceeded after ResearchAgent")
    return result


def _strategy(state: PlanState) -> PlanState:
    job_id = state["job_id"]
    publish_log(job_id, json.dumps({"type": "trace", "agent": "StrategyAgent", "status": "started", "timestamp": ""}))
    agent = StrategyAgent()
    _t0 = time.perf_counter()
    result = agent.run(state)
    _elapsed = int((time.perf_counter() - _t0) * 1000)
    publish_log(job_id, json.dumps({"type": "trace", "agent": "StrategyAgent", "status": "completed", "latency_ms": _elapsed, "timestamp": ""}))
    if token_tracker.get_cost() > settings.cost_limit_usd:
        raise Exception(f"Cost limit exceeded after StrategyAgent")
    return result


def _critic(state: PlanState) -> PlanState:
    job_id = state["job_id"]
    publish_log(job_id, json.dumps({"type": "trace", "agent": "CriticAgent", "status": "started", "timestamp": ""}))
    agent = CriticAgent()
    _t0 = time.perf_counter()
    result = agent.run(state)
    _elapsed = int((time.perf_counter() - _t0) * 1000)
    publish_log(job_id, json.dumps({"type": "trace", "agent": "CriticAgent", "status": "completed", "latency_ms": _elapsed, "timestamp": ""}))

    # Increment retry counter HERE in the node that returns state
    # so LangGraph sees the updated value
    if not result.get("critique", {}).get("pass", True):
        result["critique_retries"] = result.get("critique_retries", 0) + 1

    if token_tracker.get_cost() > settings.cost_limit_usd:
        raise Exception(f"Cost limit exceeded after CriticAgent")
    return result


def _should_retry(state: PlanState) -> str:
    critique = state.get("critique", {})
    retries = state.get("critique_retries", 0)

    if not critique.get("pass", True) and retries < settings.max_critique_retries:
        return "strategy"
    return "planner"


def _planner(state: PlanState) -> PlanState:
    job_id = state["job_id"]
    publish_log(job_id, json.dumps({"type": "trace", "agent": "PlannerAgent", "status": "started", "timestamp": ""}))
    agent = PlannerAgent()
    _t0 = time.perf_counter()
    result = agent.run(state)
    _elapsed = int((time.perf_counter() - _t0) * 1000)
    publish_log(job_id, json.dumps({"type": "trace", "agent": "PlannerAgent", "status": "completed", "latency_ms": _elapsed, "timestamp": ""}))
    if token_tracker.get_cost() > settings.cost_limit_usd:
        raise Exception(f"Cost limit exceeded after PlannerAgent")
    return result


def _qa(state: PlanState) -> PlanState:
    job_id = state["job_id"]
    publish_log(job_id, json.dumps({"type": "trace", "agent": "QAAgent", "status": "started", "timestamp": ""}))
    agent = QAAgent()
    _t0 = time.perf_counter()
    result = agent.run(state)
    _elapsed = int((time.perf_counter() - _t0) * 1000)
    publish_log(job_id, json.dumps({"type": "trace", "agent": "QAAgent", "status": "completed", "latency_ms": _elapsed, "timestamp": ""}))
    if token_tracker.get_cost() > settings.cost_limit_usd:
        raise Exception(f"Cost limit exceeded after QAAgent")
    return result


def _formatter(state: PlanState) -> PlanState:
    job_id = state["job_id"]
    publish_log(job_id, json.dumps({"type": "trace", "agent": "FormatterAgent", "status": "started", "timestamp": ""}))
    agent = FormatterAgent()
    _t0 = time.perf_counter()
    result = agent.run(state)
    _elapsed = int((time.perf_counter() - _t0) * 1000)
    publish_log(job_id, json.dumps({"type": "trace", "agent": "FormatterAgent", "status": "completed", "latency_ms": _elapsed, "timestamp": ""}))
    if token_tracker.get_cost() > settings.cost_limit_usd:
        raise Exception(f"Cost limit exceeded after FormatterAgent")
    return result


def _memory_store(state: PlanState) -> PlanState:
    job_id = state["job_id"]
    publish_log(job_id, json.dumps({"type": "trace", "agent": "MemoryAgent", "status": "started", "timestamp": ""}))
    agent = MemoryAgent()
    _t0 = time.perf_counter()
    result = agent.store(state)
    _elapsed = int((time.perf_counter() - _t0) * 1000)
    publish_log(job_id, json.dumps({"type": "trace", "agent": "MemoryAgent", "status": "completed", "latency_ms": _elapsed, "timestamp": ""}))
    if token_tracker.get_cost() > settings.cost_limit_usd:
        raise Exception(f"Cost limit exceeded after MemoryAgent (store)")
    return result


graph = StateGraph(PlanState)

graph.add_node("orchestrator", _orchestrator)
graph.add_node("memory_retrieve", _memory_retrieve)
graph.add_node("research", _research)
graph.add_node("strategy", _strategy)
graph.add_node("critic", _critic)
graph.add_node("planner", _planner)
graph.add_node("qa", _qa)
graph.add_node("formatter", _formatter)
graph.add_node("memory_store", _memory_store)

graph.set_entry_point("orchestrator")
graph.add_edge("orchestrator", "memory_retrieve")
graph.add_edge("memory_retrieve", "research")
graph.add_edge("research", "strategy")
graph.add_edge("strategy", "critic")
graph.add_conditional_edges(
    "critic",
    _should_retry,
    {
        "strategy": "strategy",
        "planner": "planner"
    }
)
graph.add_edge("planner", "qa")
graph.add_edge("qa", "formatter")
graph.add_edge("formatter", "memory_store")
graph.add_edge("memory_store", END)

plan_workflow = graph.compile()


def run_plan_workflow(job_id: str, user_prompt: str) -> dict:
    token_tracker.reset()  # reset per job

    initial_state: PlanState = {
        "job_id": job_id,
        "user_prompt": user_prompt,
        "company": "",
        "product": "",
        "target_audience": "",
        "goals": [],
        "constraints": [],
        "memory_context": [],
        "research_findings": {},
        "strategy_output": {},
        "critique": {},
        "critique_retries": 0,
        "execution_plan": [],
        "qa_score": 0.0,
        "structured_json": {},
        "markdown_output": "",
        "logs": [],
        "token_usage": {},
    }
    return plan_workflow.invoke(initial_state)