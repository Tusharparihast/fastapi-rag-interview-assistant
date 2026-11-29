from typing import Annotated, Literal

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session
from tempfile import NamedTemporaryFile
from pathlib import Path

from app.db.session import get_db
from app.schemas.document import DocumentResponse
from app.services.ingestion import ingest_document

router = APIRouter()


@router.post("/", response_model=DocumentResponse, status_code=201)
async def upload_document(
    file: Annotated[UploadFile, File()],
    strategy: Annotated[Literal["fixed", "recursive"], Form()],
    chunk_size: Annotated[int, Form()] = 1000,
    overlap: Annotated[int, Form()] = 200,
    db: Session = Depends(get_db),
) -> DocumentResponse:
    """Upload and process a PDF or TXT document."""

    extension = Path(file.filename or "").suffix.lower()

    if extension not in {".pdf", ".txt"}:
        raise HTTPException(
            status_code=400,
            detail="Only PDF and TXT files are supported.",
        )

    if chunk_size <= 0 or overlap < 0 or overlap >= chunk_size:
        raise HTTPException(
            status_code=400,
            detail="Invalid chunk size or overlap.",
        )

    try:
        with NamedTemporaryFile(
            delete=False,
            suffix=extension,
        ) as temp_file:
            content = await file.read()
            temp_file.write(content)
            temp_path = temp_file.name

        try:
            document = ingest_document(
                db=db,
                file_path=temp_path,
                filename=file.filename or "uploaded_document",
                strategy=strategy,
                chunk_size=chunk_size,
                overlap=overlap,
            )
        finally:
            Path(temp_path).unlink(missing_ok=True)

        return document

    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="Document ingestion failed.",
        ) from exc
    finally:
        await file.close()