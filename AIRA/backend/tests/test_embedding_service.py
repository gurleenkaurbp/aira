
import json
from unittest.mock import MagicMock, patch

import pytest

from app.rag.embeddings.embedding_service import (
    EmbeddingService,
    EmbeddingServiceError,
)



def mock_ollama_response(embeddings):
    response = MagicMock()

    response.read.return_value = json.dumps(
        {"embeddings": embeddings}
    ).encode("utf-8")

    # Make the context manager return the configured response.
    response.__enter__.return_value = response

    return response



def test_embed_text_returns_embedding():
    service = EmbeddingService()

    with patch(
        "app.rag.embeddings.embedding_service.urlopen",
        return_value=mock_ollama_response([[0.1, 0.2, 0.3]]),
    ):
        result = service.embed_text("Database connection timeout")

    assert result == [0.1, 0.2, 0.3]


def test_embed_documents_preserves_metadata():
    service = EmbeddingService()

    documents = [
        {
            "content": "Database connection timeout",
            "metadata": {
                "service_name": "customer-service",
                "chunk_index": 0,
            },
        }
    ]

    with patch(
        "app.rag.embeddings.embedding_service.urlopen",
        return_value=mock_ollama_response([[0.1, 0.2, 0.3]]),
    ):
        results = service.embed_documents(documents)

    assert len(results) == 1
    assert results[0]["embedding"] == [0.1, 0.2, 0.3]
    assert results[0]["metadata"] == documents[0]["metadata"]
    assert results[0]["content"] == documents[0]["content"]


def test_embed_documents_returns_empty_list_for_empty_input():
    service = EmbeddingService()

    assert service.embed_documents([]) == []


def test_embed_text_rejects_empty_input():
    service = EmbeddingService()

    with pytest.raises(ValueError):
        service.embed_text("   ")


def test_embed_documents_rejects_missing_content():
    service = EmbeddingService()

    with pytest.raises(ValueError):
        service.embed_documents([{"metadata": {"service_name": "customer-service"}}])


def test_service_reports_ollama_connection_failure():
    service = EmbeddingService()

    from urllib.error import URLError

    with patch(
        "app.rag.embeddings.embedding_service.urlopen",
        side_effect=URLError("Connection refused"),
    ):
        with pytest.raises(EmbeddingServiceError):
            service.embed_text("Database connection timeout")
