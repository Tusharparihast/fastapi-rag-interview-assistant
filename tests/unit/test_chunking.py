
import pytest

from app.services.chunking import fixed_size_chunk, recursive_chunk


# Fixed-size chunking tests

def test_fixed_size_chunking():
    text = "A" * 2500

    chunks = fixed_size_chunk(text, chunk_size=1000, overlap=200)

    assert len(chunks) == 4
    assert len(chunks[0]) == 1000
    assert len(chunks[1]) == 1000
    assert len(chunks[2]) == 900
    assert len(chunks[3]) == 100

    # Check overlapping content
    assert chunks[0][800:] == chunks[1][:200]
    assert chunks[1][800:] == chunks[2][:200]
    assert chunks[2][-100:] == chunks[3]


def test_empty_text():
    assert fixed_size_chunk("") == []


def test_invalid_chunk_size():
    with pytest.raises(ValueError):
        fixed_size_chunk("Sample text", chunk_size=0)


def test_invalid_overlap():
    with pytest.raises(ValueError):
        fixed_size_chunk("Sample text", chunk_size=100, overlap=100)


# Recursive chunking tests

def test_recursive_chunking():
    text = (
        "First paragraph contains some information.\n\n"
        "Second paragraph contains more information.\n\n"
        "Third paragraph contains additional information."
    )

    chunks = recursive_chunk(text, chunk_size=50, overlap=10)

    assert len(chunks) > 1
    assert all(len(chunk) <= 50 for chunk in chunks)


def test_recursive_empty_text():
    assert recursive_chunk("") == []


def test_recursive_invalid_size():
    with pytest.raises(ValueError):
        recursive_chunk("Sample text", chunk_size=0)


def test_recursive_invalid_overlap():
    with pytest.raises(ValueError):
        recursive_chunk("Sample text", chunk_size=100, overlap=100)
