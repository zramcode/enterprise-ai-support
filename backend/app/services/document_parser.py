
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
    structured_blocks = []

    with pymupdf.open(file_path) as pdf:
        for page_number, page in enumerate(pdf, start=1):

            page_dict = page.get_text("dict")
            page_lines = []

            # Step 1: Extract each line independently
            for block in page_dict["blocks"]:
                if block.get("type") != 0:
                    continue

                for line in block.get("lines", []):
                    spans = line.get("spans", [])

                    line_text = "".join(
                        span.get("text", "")
                        for span in spans
                    ).strip()

                    if not line_text:
                        continue

                    font_sizes = [
                        span.get("size", 0)
                        for span in spans
                        if span.get("text", "").strip()
                    ]

                    bold_count = sum(
                        1 for span in spans
                        if span.get("text", "").strip()
                        and span.get("flags", 0) & 16
                    )

                    span_count = sum(
                        1 for span in spans
                        if span.get("text", "").strip()
                    )

                    page_lines.append({
                        "text": line_text,
                        "y0": line["bbox"][1],
                        "x0": line["bbox"][0],
                        "avg_font_size": (
                            sum(font_sizes) / len(font_sizes)
                            if font_sizes else 0
                        ),
                        "max_font_size": max(font_sizes, default=0),
                        "bold_ratio": (
                            bold_count / span_count
                            if span_count else 0
                        ),
                    })

            if not page_lines:
                continue

            # Step 2: Sort lines by their vertical position
            page_lines.sort(key=lambda item: (item["y0"], item["x0"]))

            # Step 3: Estimate normal line spacing
            gaps = [
                page_lines[i + 1]["y0"] - page_lines[i]["y0"]
                for i in range(len(page_lines) - 1)
                if page_lines[i + 1]["y0"] > page_lines[i]["y0"]
            ]

            normal_gap = median(gaps) if gaps else 0

            # Step 4: Estimate body font size
            font_sizes = [
                line["avg_font_size"]
                for line in page_lines
                if line["avg_font_size"] > 0
            ]

            body_font_size = (
                median(font_sizes) if font_sizes else 0
            )

            current_paragraph = []

            def flush_paragraph():
                nonlocal current_paragraph

                if not current_paragraph:
                    return

                structured_blocks.append({
                    "type": "paragraph",
                    "text": " ".join(
                        item["text"] for item in current_paragraph
                    ),
                    "page_number": page_number,
                })

                current_paragraph = []

            # Step 5: Detect headings and build paragraphs
            for index, line in enumerate(page_lines):

                text = line["text"]

                next_line = (
                    page_lines[index + 1]
                    if index + 1 < len(page_lines)
                    else None
                )

                is_heading = False

                # Rule 1: Font size or bold-based detection
                if (
                    len(text) <= 150
                    and (
                        (
                            body_font_size > 0
                            and line["max_font_size"]
                            >= body_font_size * 1.18
                        )
                        or (
                            line["bold_ratio"] >= 0.6
                            and len(text) <= 100
                        )
                    )
                ):
                    is_heading = True

                # Rule 2: Layout-based detection
                if (
                    not is_heading
                    and next_line
                    and normal_gap > 0
                ):
                    gap = next_line["y0"] - line["y0"]

                    if (
                        len(text) <= 100
                        and len(next_line["text"]) > max(30, len(text) * 1.2)
                        and gap < normal_gap * 0.75
                    ):
                        is_heading = True

                if is_heading:
                    flush_paragraph()

                    structured_blocks.append({
                        "type": "heading",
                        "text": text,
                        "page_number": page_number,
                    })

                    continue

                # Step 6: Separate paragraphs using vertical spacing
                if current_paragraph and normal_gap > 0:
                    gap = line["y0"] - current_paragraph[-1]["y0"]

                    if gap > normal_gap * 1.4:
                        flush_paragraph()

                current_paragraph.append(line)

            flush_paragraph()

    return structured_blocks


# Backward-compatible plain-text extraction.
def extract_text(file_path: Path) -> str:
    blocks = extract_document_structure(file_path)

    return "\n\n".join(
        block["text"]
        for block in blocks
    )
