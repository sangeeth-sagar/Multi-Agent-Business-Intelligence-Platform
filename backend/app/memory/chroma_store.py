from typing import Optional, Any
import chromadb
from chromadb.config import Settings as ChromaSettings
from langchain_google_genai import GoogleGenerativeAIEmbeddings
import structlog

from app.config import get_settings

logger = structlog.get_logger()


class ChromaMemoryStore:
    def __init__(self):
        self.settings = get_settings()
        self._client: Optional[chromadb.PersistentClient] = None
        self._collection: Optional[chromadb.Collection] = None
        self._embeddings: Optional[GoogleGenerativeAIEmbeddings] = None

    def _get_embeddings(self) -> GoogleGenerativeAIEmbeddings:
        if self._embeddings is None:
            self._embeddings = GoogleGenerativeAIEmbeddings(
                model="models/gemini-embedding-001",
                google_api_key=self.settings.google_api_key
            )
        return self._embeddings

    def _get_collection(self) -> chromadb.Collection:
        if self._client is None:
            self._client = chromadb.PersistentClient(
                path=self.settings.chroma_db_path,
                settings=ChromaSettings(anonymized_telemetry=False)
            )
        if self._collection is None:
            self._collection = self._client.get_or_create_collection(
                name="business_plans",
                metadata={"description": "Business plan memory store"}
            )
        return self._collection

    def store(
        self,
        job_id: str,
        content: str,
        company: Optional[str] = None,
        metadata: Optional[dict] = None
    ) -> bool:
        try:
            collection = self._get_collection()
            doc_metadata = {
                "job_id": job_id,
                "company": company or "unknown",
                "timestamp": metadata.get("timestamp", "") if metadata else ""
            }
            if metadata:
                doc_metadata.update(metadata)

            collection.add(
                documents=[content],
                ids=[job_id],
                metadatas=[doc_metadata]
            )
            logger.info("memory_stored", job_id=job_id, content_length=len(content))
            return True
        except Exception as e:
            logger.error("memory_store_failed", job_id=job_id, error=str(e))
            return False

    def retrieve(self, query: str, top_k: int = 3) -> list[dict[str, Any]]:
        try:
            collection = self._get_collection()
            embedding = self._get_embeddings()
            query_embedding = embedding.embed_query(query)

            results = collection.query(
                query_embeddings=[query_embedding],
                n_results=top_k
            )

            retrieved = []
            if results.get("documents") and results["documents"][0]:
                for i, doc in enumerate(results["documents"][0]):
                    retrieved.append({
                        "id": results["ids"][0][i],
                        "content": doc,
                        "metadata": results["metadatas"][0][i] if results.get("metadatas") else {},
                        "distance": results["distances"][0][i] if results.get("distances") else 0.0
                    })

            logger.info("memory_retrieved", query=query[:50], results_count=len(retrieved))
            return retrieved
        except Exception as e:
            logger.error("memory_retrieve_failed", query=query[:50], error=str(e))
            return []

    def delete(self, job_id: str) -> bool:
        try:
            collection = self._get_collection()
            collection.delete(ids=[job_id])
            logger.info("memory_deleted", job_id=job_id)
            return True
        except Exception as e:
            logger.error("memory_delete_failed", job_id=job_id, error=str(e))
            return False


_instance: "ChromaMemoryStore | None" = None


def get_chroma_store() -> "ChromaMemoryStore":
    """
    Lazy singleton accessor.
    ChromaDB PersistentClient (and its file lock) is created on first call,
    inside a Celery task — never at module import time.
    """
    global _instance
    if _instance is None:
        _instance = ChromaMemoryStore()
    return _instance