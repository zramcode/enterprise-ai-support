
from langchain_text_splitters import RecursiveCharacterTextSplitter


def build_chunks(
    blocks: list[dict],
    chunk_size: int = 1000,
    chunk_overlap: int = 100,
) -> list[dict]:
    """
    Build structure-aware chunks from extracted document blocks.
    """

    if chunk_size < 1:
        raise ValueError("chunk_size must be greater than zero.")

    if chunk_overlap < 0 or chunk_overlap >= chunk_size:
        raise ValueError(
            "chunk_overlap must be >= 0 and smaller than chunk_size."
        )

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=[
            "\n\n",
            "\n",
            ". ",
            "? ",
            "! ",
            "; ",
            ", ",
            " ",
            "",
        ],
        length_function=len,
        keep_separator=True,
    )

    chunks = []

    current_section = "General"
    current_paragraphs = []
    current_size = 0
    current_pages = []
    paragraph_start = None
    paragraph_end = None

    def flush_current_chunk():
        nonlocal current_paragraphs
        nonlocal current_size
        nonlocal current_pages
        nonlocal paragraph_start
        nonlocal paragraph_end

        if not current_paragraphs:
            return

        content = "\n\n".join(current_paragraphs).strip()
        page_numbers = sorted(set(current_pages))

        chunks.append(
            {
                "content": content,
                "section_title": current_section,
                "page_number": (
                    page_numbers[0]
                    if page_numbers
                    else None
                ),
                "metadata": {
                    "paragraph_start": paragraph_start,
                    "paragraph_end": paragraph_end,
                    "page_numbers": page_numbers,
                    "chunking_strategy": "structure_aware",
                },
            }
        )

        current_paragraphs = []
        current_size = 0
        current_pages = []
        paragraph_start = None
        paragraph_end = None

    def add_paragraph(
        text: str,
        paragraph_index: int,
        page_numbers: list[int],
    ):
        nonlocal current_size
        nonlocal paragraph_start
        nonlocal paragraph_end
        nonlocal current_pages

        text = text.strip()

        if not text:
            return

        # Split only when a single paragraph is too large.
        if len(text) > chunk_size:
            flush_current_chunk()

            parts = splitter.split_text(text)

            for part in parts:
                if not part.strip():
                    continue

                chunks.append(
                    {
                        "content": part.strip(),
                        "section_title": current_section,
                        "page_number": (
                            page_numbers[0]
                            if page_numbers
                            else None
                        ),
                        "metadata": {
                            "paragraph_start": paragraph_index,
                            "paragraph_end": paragraph_index,
                            "page_numbers": sorted(set(page_numbers)),
                            "chunking_strategy": "structure_aware",
                            "split_reason": "oversized_paragraph",
                        },
                    }
                )

            return

        additional_size = (
            len(text)
            if not current_paragraphs
            else len(text) + 2
        )

        if (
            current_paragraphs
            and current_size + additional_size > chunk_size
        ):
            flush_current_chunk()

        if paragraph_start is None:
            paragraph_start = paragraph_index

        paragraph_end = paragraph_index

        current_paragraphs.append(text)
        current_size += (
            len(text)
            if current_size == 0
            else len(text) + 2
        )

        current_pages.extend(page_numbers)

    paragraph_index = 0

    for block in blocks:
        block_type = block.get("type")
        text = block.get("text", "").strip()

        if not text:
            continue

        if block_type == "heading":
            # Never mix two sections in one chunk.
            flush_current_chunk()

            current_section = text
            continue

        if block_type != "paragraph":
            continue

        paragraph_index += 1

        page_numbers = block.get("page_numbers") or []

        if not page_numbers and block.get("page_number") is not None:
            page_numbers = [block["page_number"]]

        add_paragraph(
            text=text,
            paragraph_index=paragraph_index,
            page_numbers=page_numbers,
        )

    flush_current_chunk()

    return chunks
