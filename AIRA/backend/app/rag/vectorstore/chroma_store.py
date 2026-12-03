
from pathlib import Path
from typing import Any

import chromadb


class ChromaStoreError(Exception):
    """Raised when a ChromaDB storage operation fails."""


class ChromaStore:
    """Persistent vector storage for AIRA operational runbooks."""

    def __init__(
        self,
        persist_directory: str | Path = "./data/chroma",
        collection_name: str = "aira_runbooks",
    ):
        if not collection_name.strip():
            raise ValueError("collection_name cannot be empty")

        self.persist_directory = Path(persist_directory)
        self.persist_directory.mkdir(parents=True, exist_ok=True)

        self.client = chromadb.PersistentClient(
            path=str(self.persist_directory)
        )

        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"},
        )

    @staticmethod
    def _document_id(metadata: dict[str, Any]) -> str:
        """Create a stable ID from source filename and chunk index."""

        source = metadata.get("source")
        chunk_index = metadata.get("chunk_index")

        if not isinstance(source, str) or not source.strip():
            raise ValueError("Document metadata must contain a source")

        if (
            not isinstance(chunk_index, int)
            or isinstance(chunk_index, bool)
            or chunk_index < 0
        ):
            raise ValueError(
                "Document metadata must contain a valid chunk_index"
            )

        return f"{source}::chunk-{chunk_index}"

    def upsert_documents(
        self,
        documents: list[dict[str, Any]],
    ) -> int:
        """
        Insert or update embedded chunks.

        Each document must contain:
        - content
        - metadata: source, service_name, chunk_index
        - embedding
        """

        if not documents:
            return 0

        ids = []
        contents = []
        metadatas = []
        embeddings = []

        for document in documents:
            content = document.get("content")
            metadata = document.get("metadata")
            embedding = document.get("embedding")

            if not isinstance(content, str) or not content.strip():
                raise ValueError("Every document needs non-empty content")

            if not isinstance(metadata, dict):
                raise ValueError("Every document needs metadata")

            service_name = metadata.get("service_name")

            if not isinstance(service_name, str) or not service_name.strip():
                raise ValueError("Metadata must contain service_name")

            if not isinstance(embedding, list) or not embedding:
                raise ValueError("Every document needs an embedding")

            if any(
                not isinstance(value, (int, float))
                or isinstance(value, bool)
                for value in embedding
            ):
                raise ValueError("Embedding must contain numeric values")

            document_id = self._document_id(metadata)

            # ChromaDB metadata supports scalar values.
            chroma_metadata = {
                key: value
                for key, value in metadata.items()
                if isinstance(value, (str, int, float, bool))
            }

            ids.append(document_id)
            contents.append(content)
            metadatas.append(chroma_metadata)
            embeddings.append(embedding)

        dimensions = {len(embedding) for embedding in embeddings}

        if len(dimensions) != 1:
            raise ValueError("All embeddings must have the same dimensions")

        try:
            self.collection.upsert(
                ids=ids,
                documents=contents,
                metadatas=metadatas,
                embeddings=embeddings,
            )
        except Exception as exc:
            raise ChromaStoreError(
                f"Failed to store documents in ChromaDB: {exc}"
            ) from exc

        return len(ids)

    def search(
        self,
        query_embedding: list[float],
        top_k: int = 5,
        service_name: str | None = None,
    ) -> list[dict[str, Any]]:
        """Search for the most relevant stored runbook chunks."""

        if not query_embedding or any(
            not isinstance(value, (int, float))
            or isinstance(value, bool)
            for value in query_embedding
        ):
            raise ValueError("A valid numeric query embedding is required")

        if top_k <= 0:
            raise ValueError("top_k must be greater than zero")

        if service_name is not None and not service_name.strip():
            raise ValueError("service_name cannot be empty")

        if self.collection.count() == 0:
            return []

        where = {"service_name": service_name} if service_name else None

        try:
            result = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=min(top_k, self.collection.count()),
                where=where,
                include=["documents", "metadatas", "distances"],
            )
        except Exception as exc:
            raise ChromaStoreError(
                f"ChromaDB search failed: {exc}"
            ) from exc

        matches = []

        ids = result["ids"][0]
        documents = result["documents"][0]
        metadatas = result["metadatas"][0]
        distances = result["distances"][0]

        for document_id, content, metadata, distance in zip(
            ids, documents, metadatas, distances
        ):
            matches.append({
                "id": document_id,
                "content": content,
                "metadata": metadata,
                "distance": distance,
            })

        return matches

    def count(self) -> int:
        """Return the number of stored chunks."""
        return self.collection.count()
