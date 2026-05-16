from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.language_models import BaseChatModel
import structlog
from app.config import get_settings

logger = structlog.get_logger()

PRIMARY_MODEL  = "gemini-3.1-flash-lite"
FALLBACK_MODEL = "gemini-2.0-flash"

ROUTING = {
    "summarization": "gemini-3.1-flash-lite",
    "strategy":      "gemini-3.1-flash-lite",
    "critique":      "gemini-3.1-flash-lite",
    "extraction":    "gemini-3.1-flash-lite",
    "embedding":     "models/gemini-embedding-001",
    "planning":      "gemini-3.1-flash-lite",
    "qa":            "gemini-3.1-flash-lite",
    "formatter":     "gemini-3.1-flash-lite",
}


def get_llm(task_type: str) -> BaseChatModel:
    settings = get_settings()
    model_name = ROUTING.get(task_type, PRIMARY_MODEL)

    def _create(model: str) -> ChatGoogleGenerativeAI:
        return ChatGoogleGenerativeAI(
            model=model,
            google_api_key=settings.google_api_key,
            temperature=0.7,
            convert_system_message_to_human=True,
        )

    try:
        llm = _create(model_name)
        logger.info("llm_created", model=model_name, task_type=task_type)
        return llm
    except Exception as e:
        logger.warning("llm_primary_failed", model=model_name, error=str(e))
        return _create(FALLBACK_MODEL)


def get_embedding_model() -> str:
    return ROUTING.get("embedding", "models/gemini-embedding-001")