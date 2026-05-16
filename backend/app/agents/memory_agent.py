from datetime import datetime
import structlog

from app.agents.base import BaseAgent, PlanState
from app.memory.chroma_store import get_chroma_store
from app.observability import tracer

logger = structlog.get_logger()


class MemoryAgent(BaseAgent):
    """Retrieves and stores similar past plans from vector memory.

    Uses ChromaDB to store and retrieve semantic similar business
    plans for context in strategy formulation.
    """

    def __init__(self):
        super().__init__("MemoryAgent")

    def retrieve(self, state: PlanState) -> PlanState:
        query = state["user_prompt"]
        with tracer.trace(self.name, state["job_id"], "retrieve") as ctx:
            results = get_chroma_store().retrieve(query=query, top_k=3)
            ctx.input_tokens = len(query) // 4
            ctx.output_tokens = len(str(results)) // 4

        context_docs = []
        for result in results:
            context_docs.append(result["content"])
            self._log(state, f"Retrieved similar plan: {result['id']}")

        state["memory_context"] = context_docs

        if context_docs:
            self._log(state, f"Retrieved {len(context_docs)} similar plans from memory")
        else:
            self._log(state, "No similar plans found in memory")

        return state

    def store(self, state: PlanState) -> PlanState:
        job_id = state["job_id"]
        content = state.get("markdown_output", "")

        with tracer.trace(self.name, job_id, "store") as ctx:
            ctx.input_tokens = len(content) // 4
            ctx.output_tokens = 100

            success = get_chroma_store().store(
                job_id=job_id,
                content=content,
                metadata={"timestamp": datetime.utcnow().isoformat()}
            )

        if success:
            self._log(state, f"Stored plan {job_id} to memory")
        else:
            self._log(state, f"Failed to store plan {job_id} to memory")

        return state

    def run(self, state: PlanState) -> PlanState:
        """Execute memory retrieval and populate memory_context in state.

        Args:
            state: Current workflow state containing user_prompt.

        Returns:
            Updated PlanState with memory_context containing similar past plans.
        """
        self._log(state, "Starting memory retrieval")
        state = self.retrieve(state)
        return state