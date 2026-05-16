from abc import ABC, abstractmethod
from typing import TypedDict
import structlog

logger = structlog.get_logger()


class PlanState(TypedDict):
    job_id: str
    user_prompt: str
    company: str
    product: str
    target_audience: str
    goals: list[str]
    constraints: list[str]
    memory_context: list[str]
    research_findings: dict
    strategy_output: dict
    critique: dict
    critique_retries: int
    execution_plan: list[dict]
    qa_score: float
    structured_json: dict
    markdown_output: str
    logs: list[str]
    token_usage: dict


class BaseAgent(ABC):
    def __init__(self, name: str):
        self.name = name
        self.logger = logger.bind(agent=name)

    @abstractmethod
    def run(self, state: PlanState) -> PlanState:
        pass

    def _log(self, state: PlanState, message: str) -> None:
        state["logs"].append(f"[{self.name}] {message}")
        self.logger.info(message, job_id=state.get("job_id"))

    def _log_error(self, state: PlanState, message: str, error: Exception) -> None:
        error_msg = f"{message}: {str(error)}"
        state["logs"].append(f"[{self.name}] ERROR: {error_msg}")
        self.logger.error(message, job_id=state.get("job_id"), error=str(error))