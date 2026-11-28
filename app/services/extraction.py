from pathlib import Path
import pymupdf

def extract_text(file_path: str) -> str:
    path = Path(file_path)
    extension = path.suffix.lower()

    if extension == ".pdf":
        text = _extract_pdf(path)

    elif extension == ".txt":
        text = path.read_text(encoding = "utf-8")

    else:
        raise ValueError("Unsupported file format. Only PDF and TXT are supported.")

    text = text.strip()

    if not text:
        raise ValueError("The document contains no extractable text.")
    return text


def _extract_pdf(path: Path) -> str:
    extracted_pages = []

    with pymupdf.open(path) as document:
        for page in document:
            extracted_pages.append(page.get_text())

    return "\n".join(extracted_pages)