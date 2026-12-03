
from app.ai.rag_retriever import RAGRetriever


def test_format_context_returns_no_results_message():
    result = RAGRetriever.format_context([])

    assert "No relevant runbook documents" in result


def test_format_context_includes_source_and_content():
    documents = [
        {
            "content": "Check database connection pool utilisation.",
            "metadata": {
                "source": "customer-service_runbook.docx",
                "service_name": "customer-service",
                "chunk_index": 0,
            },
            "distance": 0.25,
        }
    ]

    result = RAGRetriever.format_context(documents)

    assert "customer-service_runbook.docx" in result
    assert "customer-service" in result
    assert "database connection pool utilisation" in result


def test_retrieve_rejects_empty_query():
    retriever = RAGRetriever.__new__(RAGRetriever)
    retriever.top_k = 3

    import pytest

    with pytest.raises(ValueError):
        retriever.retrieve("")
