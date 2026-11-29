from pathlib import Path
from typing import Literal
from sqlalchemy.orm import Session

from app.db.models.document import Document
from app.db.models.document_chunk import Documentchunk
from app.services.extraction import extract_text
from app.services.chunking import fixed_size_chunk, recursive_chunk
from app.services.embeddings import embed_document
from app.services.vector_store import store_chunks


def ingest_document(
        db: Session,
        file_path: str,
        filename: str,
        strategy: Literal["fixed", "recursive"],
        chunk_size: int = 1000,
        overlap: int = 200,

) -> Document:

    try: 
        # 1. Extract document text
        text = extract_text(file_path)

        # 2. Apply the selected chunking strategy
        if strategy == "fixed":
            chunks = fixed_size_chunk(text, chunk_size, overlap)
        elif strategy == "recursive":
            chunks = recursive_chunk(text, chunk_size, overlap)
        else:
            raise ValueError("Invalid chunking strategy. Choose 'fixed' or 'recursive'.")

        if not chunks:
            raise ValueError("No chunks were created from the document.")

        # 3. Geneate embeddings for the chunks
        embeddings = [embed_document(chunk) for chunk in chunks]

        # 4. Create document metadata in PostgreSQL
        document = Document(
            filename=filename,
            file_type=Path(file_path).suffix.lower().lstrip("."),
            total_chunks=len(chunks),
        )

        db.add(document)
        db.flush()

        # 5. Store vectors in Qdrant
        store_chunks(
            chunks=chunks,
            embeddings=embeddings,
            document_id=str(document.id),
        )

        # 6. Store chunk metadata in PostgreSQL
        for index, chunk in enumerate(chunks):
            document_chunk = Documentchunk(
                document_id=document.id,
                chunk_index=index,
                content=chunk,
            )
            db.add(document_chunk)

        db.commit()
        db.refresh(document)

        return document

    except Exception:
        db.rollback()
        raise