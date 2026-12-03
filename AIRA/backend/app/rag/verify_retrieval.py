
from pathlib import Path

from app.rag.embeddings.embedding_service import EmbeddingService
from app.rag.vectorstore.chroma_store import ChromaStore


PROJECT_ROOT = Path(__file__).resolve().parents[3]

CHROMA_DIRECTORY = PROJECT_ROOT / "backend" / "data" / "chroma"


def verify_retrieval():
    question = (
            "What should I investigate when inventory availability "
            "is incorrect or stock reservation fails?"
    )
    print("\nAIRA RAG RETRIEVAL TEST")
    print("-" * 55)
    print(f"\nQuestion: {question}")

    # 1. Convert the question into an embedding.
    embedding_service = EmbeddingService(
        model="nomic-embed-text"
    )

    query_embedding = embedding_service.embed_text(question)

    print(f"\nQuery embedding dimensions: {len(query_embedding)}")

    # 2. Connect to the existing persistent collection.
    vector_store = ChromaStore(
        persist_directory=CHROMA_DIRECTORY,
        collection_name="aira_runbooks",
    )

    print(f"Knowledge base records: {vector_store.count()}")

    # 3. Retrieve relevant customer-service runbook chunks.
    results = vector_store.search(
        query_embedding=query_embedding,
        top_k=3,
        service_name="inventory-service",
    )

    print(f"\nRetrieved chunks: {len(results)}")

    # 4. Display retrieved evidence.
    for index, result in enumerate(results, start=1):
        print("\n" + "=" * 55)
        print(f"RESULT {index}")
        print("=" * 55)

        print(f"Source: {result['metadata'].get('source')}")
        print(f"Service: {result['metadata'].get('service_name')}")
        print(f"Chunk: {result['metadata'].get('chunk_index')}")
        print(f"Distance: {result['distance']:.4f}")

        print("\nRetrieved content:")
        print(result["content"])

    print("\n" + "-" * 55)
    print("RAG RETRIEVAL TEST COMPLETED")


if __name__ == "__main__":
    verify_retrieval()
