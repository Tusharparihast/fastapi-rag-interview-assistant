from pathlib import Path
import pytest
import pymupdf
from app.services.extraction import extract_text


def test_txt_extraction(tmp_path: Path) -> None:
    file_path = tmp_path / "sample.txt"
    file_path.write_text("This is a sample document.", encoding = "utf-8")

    result = extract_text(str(file_path))

    assert result == "This is a sample document."

def test_unsupported_format(tmp_path: Path) -> None:
    file_path = tmp_path / "sample.docx"
    file_path.write_text("Sample content.", encoding = "utf-8")

    with pytest.raises(ValueError, match = "Unsupported file format. Only PDF and TXT are supported."):
        extract_text(str(file_path))


def test_empty_file(tmp_path: Path) -> None:
    file_path = tmp_path / "empty.txt"
    file_path.write_text("", encoding = "utf-8")

    with pytest.raises(ValueError, match = "no extractable text"):
        extract_text(str(file_path))


def test_pdf_extraction(tmp_path: Path) -> None:
    file_path = tmp_path / "sample.pdf"

    with pymupdf.open() as document:
        page = document.new_page()
        page.insert_text((72, 72), "This is a sample PDF document.")
        document.save(file_path)

    result = extract_text(str(file_path))
    assert "This is a sample PDF document." in result