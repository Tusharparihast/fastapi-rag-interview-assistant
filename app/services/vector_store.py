from uuid import uuid4
from qdrant_client import QdrantClient, models
from app.core.config import (
    QDRANT_URL,
    QDRANT_COLLECTION,
    EMBEDDING_DIMENSION,
)

client = QdrantClient(url=QDRANT_URL)

# Create the document collection if it doesn't exist.
def create_collection() -> None:
    if not client.collection_exists(QDRANT_COLLECTION):
        client.create_collection(
            collection_name = QDRANT_COLLECTION,
            vectors_config = models.VectorParams(
                size = EMBEDDING_DIMENSION,
                distance = models.Distance.COSINE
            ),
        )


def store_chunks(
        chunks: list[str],
        embeddings: list[list[float]],
        document_id: str,
) -> None:

    # Store document chunks and their embeddings in the Qdrant vector store.
    if len(chunks) != len(embeddings):
        raise ValueError("Chunks and Embeddings must have the same length.")

    points = [
        models.PointStruct(
            id = str(uuid4()),  # Generate a unique ID for each chunk
            vector = embedding,
            payload = {
                "text": chunk,
                "document_id": document_id,
                "chunk_index": index,
            },
        )
        for index, (chunk, embedding) in enumerate(zip(chunks, embeddings))
    ]

    if points:
        client.upsert(
            collection_name = QDRANT_COLLECTION,
            points = points,
        )


def search_chunks(
        query_embedding: list[float],
        limit: int = 5,
        document_id: str | None = None,
) -> list[dict]:
    """Retrieve the most relevant document chunks."""

    query_filter = None
    if document_id is not None:
        query_filter = models.Filter(
            must=[
                models.FieldCondition(
                    key="document_id",
                    match=models.MatchValue(value=document_id),
                )
            ]
        )

    results = client.query_points(
        collection_name=QDRANT_COLLECTION,
        query=query_embedding,
        query_filter=query_filter,
        limit=limit,
        with_payload=True,
    ).points

    return [
        {
            "text": result.payload["text"],
            "document_id": result.payload["document_id"],
            "chunk_index": result.payload["chunk_index"],
            "score": result.score,
        }
        for result in results
    ]    