from pathlib import Path

import fitz  # PyMuPDF
from docx import Document as WordDocument #python-docx


def extract_text(file_path: Path) -> str:
    """
    Extract text from supported document formats.
    """

    extension = file_path.suffix.lower()

    if not file_path.is_file():
        raise FileNotFoundError(
            f"File not found: {file_path}"
        )

    if extension == ".txt":
        return _extract_txt(file_path)

    if extension == ".pdf":
        return _extract_pdf(file_path)

    if extension == ".docx":
        return _extract_docx(file_path)

    raise ValueError(
        f"Unsupported file format: {extension}"
    )


def _extract_txt(file_path: Path) -> str:
    return file_path.read_text(encoding="utf-8-sig")


def _extract_pdf(file_path: Path) -> str:
    pages = []

    with fitz.open(file_path) as pdf:
        for page in pdf:
            page_text = page.get_text("text")

            if page_text.strip():
                pages.append(page_text)

    return "\n\n".join(pages)


def _extract_docx(file_path: Path) -> str:
    doc = WordDocument(file_path)

    paragraphs = [
        paragraph.text
        for paragraph in doc.paragraphs
        if paragraph.text.strip()
    ]

    return "\n\n".join(paragraphs)