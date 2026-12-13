
import re
from pathlib import Path
from statistics import median

import pymupdf
from docx import Document as WordDocument


def extract_document_structure(file_path: Path) -> list[dict]:
    """
    Extract structured document blocks.

    Each block contains:
        type: heading | paragraph
        text: extracted text
        page_number: page number or None
    """

    if not file_path.is_file():
        raise FileNotFoundError(f"File not found: {file_path}")

    extension = file_path.suffix.lower()

    if extension == ".txt":
        return _extract_txt_structure(file_path)

    if extension == ".pdf":
        return _extract_pdf_structure(file_path)

    if extension == ".docx":
        return _extract_docx_structure(file_path)

    raise ValueError(f"Unsupported file format: {extension}")


def _is_text_heading(text: str) -> bool:
    text = text.strip()

    if not text:
        return False

    # Markdown headings
    if re.match(r"^#{1,6}\s+\S", text):
        return True

    # Numbered headings: 1. Introduction, 2.1 Configuration
    if re.match(r"^\d+(?:\.\d+)*[.)]?\s+\S", text):
        return len(text) <= 150

    return False


def _extract_txt_structure(file_path: Path) -> list[dict]:
    text = file_path.read_text(encoding="utf-8-sig")

    blocks = []

    paragraphs = re.split(r"\n\s*\n", text)

    for paragraph in paragraphs:
        paragraph = paragraph.strip()

        if not paragraph:
            continue

        lines = paragraph.splitlines()
        first_line = lines[0].strip()

        if _is_text_heading(first_line):
            blocks.append({
                "type": "heading",
                "text": first_line.lstrip("#").strip(),
                "page_number": None,
            })

            remaining_text = "\n".join(lines[1:]).strip()

            if remaining_text:
                blocks.append({
                    "type": "paragraph",
                    "text": remaining_text,
                    "page_number": None,
                })

        else:
            blocks.append({
                "type": "paragraph",
                "text": paragraph,
                "page_number": None,
            })

    return blocks


def _extract_docx_structure(file_path: Path) -> list[dict]:
    doc = WordDocument(file_path)

    blocks = []

    for paragraph in doc.paragraphs:
        text = paragraph.text.strip()

        if not text:
            continue

        style_name = paragraph.style.name if paragraph.style else ""

        is_heading = (
            style_name.lower().startswith("heading")
            or style_name.lower() == "title"
            or style_name.lower() == "subtitle"
        )

        blocks.append({
            "type": "heading" if is_heading else "paragraph",
            "text": text,
            "page_number": None,
        })

    return blocks


def _extract_pdf_structure(file_path: Path) -> list[dict]:
    raw_blocks = []

    with pymupdf.open(file_path) as pdf:
        for page_number, page in enumerate(pdf, start=1):

            page_dict = page.get_text("dict")

            for block in page_dict["blocks"]:

                if block.get("type") != 0:
                    continue

                lines = []
                font_sizes = []
                bold_count = 0
                span_count = 0

                for line in block.get("lines", []):
                    line_text = ""

                    for span in line.get("spans", []):
                        span_text = span.get("text", "")

                        if span_text.strip():
                            line_text += span_text
                            font_sizes.append(span.get("size", 0))

                            # PyMuPDF bold flag
                            if span.get("flags", 0) & 16:
                                bold_count += 1

                            span_count += 1

                    if line_text.strip():
                        lines.append(line_text.strip())

                text = "\n".join(lines).strip()

                if not text:
                    continue

                avg_font_size = (
                    sum(font_sizes) / len(font_sizes)
                    if font_sizes else 0
                )

                max_font_size = max(font_sizes, default=0)

                bold_ratio = (
                    bold_count / span_count
                    if span_count else 0
                )

                raw_blocks.append({
                    "text": text,
                    "page_number": page_number,
                    "avg_font_size": avg_font_size,
                    "max_font_size": max_font_size,
                    "bold_ratio": bold_ratio,
                })

    if not raw_blocks:
        return []

    body_font_size = median(
        block["avg_font_size"]
        for block in raw_blocks
        if block["avg_font_size"] > 0
    ) if any(block["avg_font_size"] > 0 for block in raw_blocks) else 0

    structured_blocks = []

    for block in raw_blocks:
        text = block["text"]

        is_heading = (
            len(text) <= 150
            and not text.endswith((".", "?", "!", ";"))
            and (
                (
                    body_font_size > 0
                    and block["max_font_size"] >= body_font_size * 1.18
                )
                or (
                    block["bold_ratio"] >= 0.6
                    and len(text) <= 100
                )
            )
        )

        structured_blocks.append({
            "type": "heading" if is_heading else "paragraph",
            "text": text,
            "page_number": block["page_number"],
        })

    return structured_blocks


# Backward-compatible plain-text extraction.
def extract_text(file_path: Path) -> str:
    blocks = extract_document_structure(file_path)

    return "\n\n".join(
        block["text"]
        for block in blocks
    )
