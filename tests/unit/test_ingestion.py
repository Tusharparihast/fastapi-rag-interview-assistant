from unittest.mock import MagicMock
from app.services import ingestion


def test_ingest_document(monkeypatch):
    db = MagicMock()

    # Mock text extraction
    monkeypatch.setattr(
        ingestion,
        "extract_text",
        lambda file_path: "Sample document text.",
    )

    # Mock chunking
    monkeypatch.setattr(
        ingestion,
        "fixed_size_chunk",
        lambda text, chunk_size, overlap: ["Chunk 1", "Chunk 2"],
    )

    # Mock Gemini embeddings
    monkeypatch.setattr(
        ingestion,
        "embed_document",
        lambda chunk: [0.1, 0.2, 0.3],
    )

    # Mock Qdrant storage
    store_mock = MagicMock()
    monkeypatch.setattr(ingestion, "store_chunks", store_mock)

    # Simulate PostgreSQL assigning an ID
    def assign_document_id():
        document = db.add.call_args.args[0]
        document.id = 123

    db.flush.side_effect = assign_document_id

    result = ingestion.ingest_document(
        db=db,
        file_path="sample.txt",
        filename="sample.txt",
        strategy="fixed",
    )

    assert result.id == 123
    assert result.filename == "sample.txt"
    assert result.total_chunks == 2

    store_mock.assert_called_once_with(
        chunks=["Chunk 1", "Chunk 2"],
        embeddings=[[0.1, 0.2, 0.3], [0.1, 0.2, 0.3]],
        document_id="123",
    )

    assert db.add.call_count == 3
    db.commit.assert_called_once()
    db.refresh.assert_called_once_with(result)