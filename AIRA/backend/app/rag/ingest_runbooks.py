
from pathlib import Path
from typing import Any

from app.rag.loaders.docx_loader import load_runbooks
from app.rag.chunkers.text_chunker import chunk_documents
from app.rag.embeddings.embedding_service import EmbeddingService
from app.rag.vectorstore.chroma_store import ChromaStore


# Project root: AIRA/
PROJECT_ROOT = Path(__file__).resolve().parents[3]

# Runbooks are stored outside the backend folder.
DEFAULT_RUNBOOK_DIRECTORY = (
    PROJECT_ROOT / "knowledge_base" / "runbooks"
)

# ChromaDB data is stored inside backend/data/chroma.
DEFAULT_CHROMA_DIRECTORY = (
    PROJECT_ROOT / "backend" / "data" / "chroma"
)


def ingest_runbooks(
    runbook_directory: str | Path = DEFAULT_RUNBOOK_DIRECTORY,
    persist_directory: str | Path = DEFAULT_CHROMA_DIRECTORY,
) -> dict[str, Any]:
    """
    Load runbooks, create chunks, generate embeddings,
    and store them in persistent ChromaDB.
    """

    print("\nAIRA RUNBOOK INGESTION STARTED")
    print("-" * 45)

    # Step 1: Load DOCX runbooks.
    print("\nStep 1: Loading runbooks...")

    documents = load_runbooks(runbook_directory)

    print(f"Runbooks loaded: {len(documents)}")

    # Step 2: Split documents into chunks.
    print("\nStep 2: Creating text chunks...")

    chunks = chunk_documents(
        documents=documents,
        chunk_size=1000,
        chunk_overlap=150,
    )

    print(f"Chunks generated: {len(chunks)}")

    # Step 3: Generate embeddings using Ollama.
    print("\nStep 3: Generating embeddings...")

    embedding_service = EmbeddingService(
        model="nomic-embed-text",
    )

    embedded_chunks = embedding_service.embed_documents(chunks)

    dimensions = len(embedded_chunks[0]["embedding"])

    print(f"Embedded chunks: {len(embedded_chunks)}")
    print(f"Embedding dimensions: {dimensions}")

    # Step 4: Store embeddings in persistent ChromaDB.
    print("\nStep 4: Storing chunks in ChromaDB...")

    vector_store = ChromaStore(
        persist_directory=persist_directory,
        collection_name="aira_runbooks",
    )

    stored_count = vector_store.upsert_documents(embedded_chunks)

    total_count = vector_store.count()

    print(f"Chunks upserted: {stored_count}")
    print(f"Total records in ChromaDB: {total_count}")

    # Step 5: Display service coverage.
    services = sorted({
        chunk["metadata"]["service_name"]
        for chunk in embedded_chunks
    })

    print("\nService coverage:")

    for service in services:
        print(f"  - {service}")

    print("\n" + "-" * 45)
    print("AIRA RUNBOOK INGESTION COMPLETED")

    return {
        "runbooks_loaded": len(documents),
        "chunks_generated": len(chunks),
        "chunks_embedded": len(embedded_chunks),
        "embedding_dimensions": dimensions,
        "chunks_upserted": stored_count,
        "total_records": total_count,
        "services": services,
    }


if __name__ == "__main__":
    ingest_runbooks()
