
from pathlib import Path
from typing import Any

from app.core.config import settings
from app.rag.embeddings.embedding_service import EmbeddingService
from app.rag.vectorstore.chroma_store import ChromaStore


PROJECT_ROOT = Path(__file__).resolve().parents[3]
CHROMA_DIRECTORY = PROJECT_ROOT / "backend" / "data" / "chroma"


class RAGRetriever:
    """Retrieve relevant operational runbook chunks from ChromaDB."""

    def __init__(
        self,
        embedding_service: EmbeddingService | None = None,
        vector_store: ChromaStore | None = None,
        top_k: int | None = None,
    ):
        self.embedding_service = embedding_service or EmbeddingService(
            base_url=settings.OLLAMA_BASE_URL,
            model=settings.OLLAMA_EMBEDDING_MODEL,
            timeout=settings.OLLAMA_TIMEOUT,
        )

        self.vector_store = vector_store or ChromaStore(
            persist_directory=CHROMA_DIRECTORY,
            collection_name="aira_runbooks",
        )

        self.top_k = top_k or settings.RAG_TOP_K

    def retrieve(
        self,
        query: str,
        service_name: str | None = None,
    ) -> list[dict[str, Any]]:
        """Embed the query and retrieve relevant runbook chunks."""

        if not query or not query.strip():
            raise ValueError("RAG query cannot be empty.")

        if self.top_k < 1:
            raise ValueError("top_k must be at least 1.")

        query_embedding = self.embedding_service.embed_text(query)

        return self.vector_store.search(
            query_embedding=query_embedding,
            top_k=self.top_k,
            service_name=service_name,
        )

    @staticmethod
    def format_context(
        documents: list[dict[str, Any]],
    ) -> str:
        """Format retrieved chunks as evidence for an LLM prompt."""

        if not documents:
            return "No relevant runbook documents were retrieved."

        sections = []

        for index, document in enumerate(documents, start=1):
            metadata = document.get("metadata", {})

            sections.append(
                f"""
Evidence {index}
Source: {metadata.get('source', 'Unknown')}
Service: {metadata.get('service_name', 'Unknown')}
Chunk: {metadata.get('chunk_index', 'Unknown')}
Distance: {document.get('distance', 'Unknown')}

Content:
{document.get('content', '')}
""".strip()
            )

        return "\n\n---\n\n".join(sections)
