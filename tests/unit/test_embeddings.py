from app.services.embeddings import embed_document, embed_query


def test_document_embedding():
    vector = embed_document("Python is a programming language.")

    assert len(vector) == 3072
    assert all(isinstance(value, float) for value in vector)


def test_query_embedding():
    vector = embed_query("What is Python?")

    assert len(vector) == 3072
    assert all(isinstance(value, float) for value in vector)