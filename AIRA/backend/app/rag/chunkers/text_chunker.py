
from typing import Any


def chunk_document(
    document: dict[str, Any],
    chunk_size: int = 1000,
    chunk_overlap: int = 150,
) -> list[dict[str, Any]]:
    """
    Split one loaded document into overlapping text chunks.

    Each chunk retains the original document metadata and
    receives its own chunk_index.
    """

    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero")

    if chunk_overlap < 0:
        raise ValueError("chunk_overlap cannot be negative")

    if chunk_overlap >= chunk_size:
        raise ValueError("chunk_overlap must be smaller than chunk_size")

    content = document.get("content", "")

    if not isinstance(content, str) or not content.strip():
        raise ValueError("Document content must be a non-empty string")

    metadata = document.get("metadata", {})

    chunks = []
    start = 0
    chunk_index = 0

    while start < len(content):
        end = min(start + chunk_size, len(content))

        chunk_text = content[start:end].strip()

        if chunk_text:
            chunks.append({
                "content": chunk_text,
                "metadata": {
                    **metadata,
                    "chunk_index": chunk_index,
                },
            })
            chunk_index += 1

        if end == len(content):
            break

        start = end - chunk_overlap

    return chunks


def chunk_documents(
    documents: list[dict[str, Any]],
    chunk_size: int = 1000,
    chunk_overlap: int = 150,
) -> list[dict[str, Any]]:
    """Split multiple loaded documents into chunks."""

    all_chunks = []

    for document in documents:
        document_chunks = chunk_document(
            document=document,
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
        )
        all_chunks.extend(document_chunks)

    return all_chunks
