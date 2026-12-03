
import json
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class EmbeddingServiceError(Exception):
    """Raised when embedding generation fails."""


class EmbeddingService:
    def __init__(
        self,
        base_url: str = "http://localhost:11434",
        model: str = "nomic-embed-text",
        timeout: int = 60,
    ):
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout = timeout

    def _generate_embeddings(self, texts: list[str]) -> list[list[float]]:
        """Call Ollama and return embeddings for the supplied texts."""

        if not texts:
            raise ValueError("At least one text is required")

        if any(not isinstance(text, str) or not text.strip() for text in texts):
            raise ValueError("All input texts must be non-empty strings")

        payload = {
            "model": self.model,
            "input": texts,
        }

        request = Request(
            url=f"{self.base_url}/api/embed",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        try:
            with urlopen(request, timeout=self.timeout) as response:
                result = json.loads(response.read().decode("utf-8"))

        except HTTPError as exc:
            raise EmbeddingServiceError(
                f"Ollama returned HTTP {exc.code}: {exc.reason}"
            ) from exc

        except URLError as exc:
            raise EmbeddingServiceError(
                f"Could not connect to Ollama at {self.base_url}: {exc.reason}"
            ) from exc

        except (TimeoutError, OSError) as exc:
            raise EmbeddingServiceError(
                f"Communication with Ollama failed: {exc}"
            ) from exc

        except json.JSONDecodeError as exc:
            raise EmbeddingServiceError(
                "Ollama returned an invalid JSON response"
            ) from exc

        embeddings = result.get("embeddings")

        if not isinstance(embeddings, list) or len(embeddings) != len(texts):
            raise EmbeddingServiceError(
                "Ollama returned an unexpected number of embeddings"
            )

        for embedding in embeddings:
            if (
                not isinstance(embedding, list)
                or not embedding
                or any(
                    not isinstance(value, (int, float))
                    or isinstance(value, bool)
                    for value in embedding
                )
            ):
                raise EmbeddingServiceError(
                    "Ollama returned an invalid embedding vector"
                )

        dimensions = {len(embedding) for embedding in embeddings}

        if len(dimensions) != 1:
            raise EmbeddingServiceError(
                "Ollama returned embeddings with inconsistent dimensions"
            )

        return embeddings

    def embed_text(self, text: str) -> list[float]:
        """Generate an embedding for a single text."""
        embeddings = self._generate_embeddings([text])
        return embeddings[0]

    def embed_documents(
        self,
        documents: list[dict[str, Any]],
    ) -> list[dict[str, Any]]:
        """Generate embeddings while preserving document metadata."""

        if not documents:
            return []

        texts = []

        for document in documents:
            content = document.get("content")

            if not isinstance(content, str) or not content.strip():
                raise ValueError(
                    "Every document must contain non-empty string content"
                )

            texts.append(content)

        embeddings = self._generate_embeddings(texts)

        return [
            {
                **document,
                "embedding": embedding,
            }
            for document, embedding in zip(documents, embeddings)
        ]
