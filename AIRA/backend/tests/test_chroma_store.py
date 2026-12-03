
import pytest

from app.rag.vectorstore.chroma_store import ChromaStore


def create_document(
    service_name="customer-service",
    chunk_index=0,
    content="Database connection pool troubleshooting",
    embedding=None,
):
    return {
        "content": content,
        "metadata": {
            "source": f"{service_name}_runbook.docx",
            "service_name": service_name,
            "chunk_index": chunk_index,
            "file_type": "docx",
        },
        "embedding": (
            embedding if embedding is not None else [0.1, 0.2, 0.3]
        ),
    }


def test_upsert_documents_stores_chunks(tmp_path):
    store = ChromaStore(
        persist_directory=tmp_path,
        collection_name="test_store",
    )

    documents = [
        create_document(chunk_index=0),
        create_document(chunk_index=1, content="Check database pool limits"),
    ]

    stored = store.upsert_documents(documents)

    assert stored == 2
    assert store.count() == 2


def test_upsert_documents_does_not_create_duplicates(tmp_path):
    store = ChromaStore(
        persist_directory=tmp_path,
        collection_name="test_store",
    )

    document = create_document()

    store.upsert_documents([document])
    store.upsert_documents([document])

    assert store.count() == 1


def test_search_returns_relevant_documents(tmp_path):
    store = ChromaStore(
        persist_directory=tmp_path,
        collection_name="test_store",
    )

    documents = [
        create_document(
            service_name="customer-service",
            embedding=[0.1, 0.2, 0.3],
        ),
        create_document(
            service_name="payment-service",
            content="Payment gateway troubleshooting",
            embedding=[0.8, 0.7, 0.6],
        ),
    ]

    store.upsert_documents(documents)

    results = store.search(
        query_embedding=[0.1, 0.2, 0.3],
        top_k=2,
    )

    assert len(results) == 2
    assert results[0]["metadata"]["service_name"] == "customer-service"
    assert results[0]["content"] == "Database connection pool troubleshooting"


def test_search_filters_by_service_name(tmp_path):
    store = ChromaStore(
        persist_directory=tmp_path,
        collection_name="test_store",
    )

    documents = [
        create_document(service_name="customer-service"),
        create_document(
            service_name="payment-service",
            content="Payment troubleshooting",
            embedding=[0.8, 0.7, 0.6],
        ),
    ]

    store.upsert_documents(documents)

    results = store.search(
        query_embedding=[0.1, 0.2, 0.3],
        top_k=5,
        service_name="payment-service",
    )

    assert len(results) == 1
    assert results[0]["metadata"]["service_name"] == "payment-service"


def test_data_persists_after_reopening_store(tmp_path):
    first_store = ChromaStore(
        persist_directory=tmp_path,
        collection_name="test_store",
    )

    first_store.upsert_documents([create_document()])

    # Create a new client for the same persistent database.
    second_store = ChromaStore(
        persist_directory=tmp_path,
        collection_name="test_store",
    )

    assert second_store.count() == 1


def test_empty_store_returns_no_search_results(tmp_path):
    store = ChromaStore(
        persist_directory=tmp_path,
        collection_name="test_store",
    )

    results = store.search(query_embedding=[0.1, 0.2, 0.3])

    assert results == []


def test_upsert_rejects_invalid_embedding(tmp_path):
    store = ChromaStore(
        persist_directory=tmp_path,
        collection_name="test_store",
    )

    document = create_document(embedding=[])

    with pytest.raises(ValueError):
        store.upsert_documents([document])


def test_search_rejects_invalid_top_k(tmp_path):
    store = ChromaStore(
        persist_directory=tmp_path,
        collection_name="test_store",
    )

    with pytest.raises(ValueError):
        store.search(
            query_embedding=[0.1, 0.2, 0.3],
            top_k=0,
        )
