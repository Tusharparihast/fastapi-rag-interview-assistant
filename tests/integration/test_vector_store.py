from uuid import uuid4
from app.core.config import EMBEDDING_DIMENSION
from app.services.vector_store import (
    create_collection,
    store_chunks,
    search_chunks,
)


def test_vector_storage_and_search():
    # Create the collection
    create_collection()

    # Prepare sample data
    document_id = str(uuid4())
    chunk = "Python is a popular programming language."

    # Generate a test vector (not a Gemini embedding)
    vector = [0.0] * EMBEDDING_DIMENSION
    vector[0] = 1.0

    # Store the chunk and its vector
    store_chunks(
        chunks=[chunk],
        embeddings=[vector],
        document_id=document_id,
    )

    # Search using the same vector
    results = search_chunks(
        query_embedding=vector,
        limit=1,
        document_id=document_id,
    )

    assert len(results) == 1
    assert results[0]["text"] == chunk
    assert results[0]["document_id"] == document_id
    assert results[0]["score"] > 0.99