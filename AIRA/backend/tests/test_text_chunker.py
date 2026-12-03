
import pytest

from app.rag.chunkers.text_chunker import (
    chunk_document,
    chunk_documents,
)


def test_chunk_document_splits_text_with_overlap():
    document = {
        "content": "A" * 2500,
        "metadata": {
            "service_name": "customer-service",
            "source": "customer-service_runbook.docx",
        },
    }

    chunks = chunk_document(
        document,
        chunk_size=1000,
        chunk_overlap=150,
    )

    assert len(chunks) == 3
    assert len(chunks[0]["content"]) == 1000
    assert len(chunks[1]["content"]) == 1000
    assert len(chunks[2]["content"]) == 800

    assert chunks[0]["content"][-150:] == chunks[1]["content"][:150]
    assert chunks[1]["content"][-150:] == chunks[2]["content"][:150]


def test_chunk_metadata_is_preserved():
    document = {
        "content": "Operational guidance " * 100,
        "metadata": {
            "service_name": "payment-service",
            "source": "payment-service_runbook.docx",
        },
    }

    chunks = chunk_document(document, chunk_size=500, chunk_overlap=100)

    assert chunks[0]["metadata"]["service_name"] == "payment-service"
    assert chunks[0]["metadata"]["source"] == "payment-service_runbook.docx"
    assert chunks[0]["metadata"]["chunk_index"] == 0
    assert chunks[1]["metadata"]["chunk_index"] == 1


def test_chunk_document_rejects_invalid_chunk_size():
    document = {
        "content": "Some operational text",
        "metadata": {},
    }

    with pytest.raises(ValueError):
        chunk_document(document, chunk_size=0)


def test_chunk_document_rejects_invalid_overlap():
    document = {
        "content": "Some operational text",
        "metadata": {},
    }

    with pytest.raises(ValueError):
        chunk_document(document, chunk_size=100, chunk_overlap=100)


def test_chunk_document_rejects_empty_content():
    document = {
        "content": "   ",
        "metadata": {},
    }

    with pytest.raises(ValueError):
        chunk_document(document)


def test_chunk_documents_processes_multiple_documents():
    documents = [
        {
            "content": "A" * 1500,
            "metadata": {"service_name": "customer-service"},
        },
        {
            "content": "B" * 1500,
            "metadata": {"service_name": "payment-service"},
        },
    ]

    chunks = chunk_documents(documents, chunk_size=1000, chunk_overlap=100)

    assert len(chunks) == 4

    service_names = {
        chunk["metadata"]["service_name"] for chunk in chunks
    }

    assert service_names == {"customer-service", "payment-service"}
