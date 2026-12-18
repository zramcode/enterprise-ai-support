from app.services.chunking import build_chunks


def test_short_paragraphs_create_separate_chunks():
    blocks = [
        {"type": "paragraph", "text": "First short paragraph.", "page_number": 1},
        {"type": "paragraph", "text": "Second short paragraph.", "page_number": 1},
    ]

    chunks = build_chunks(blocks, chunk_size=500, chunk_overlap=80)

    assert [chunk["content"] for chunk in chunks] == [
        "First short paragraph.",
        "Second short paragraph.",
    ]


def test_oversized_paragraph_is_marked_as_continuation():
    text = " ".join(f"This is sentence number {number}." for number in range(1, 50))
    blocks = [{"type": "paragraph", "text": text, "page_number": 2}]

    chunks = build_chunks(blocks, chunk_size=300, chunk_overlap=40)

    assert len(chunks) > 1
    assert chunks[0]["metadata"]["continued_to_next"] is True
    assert chunks[-1]["metadata"]["continued_from_previous"] is True
    assert all(
        chunk["metadata"]["paragraph_start"] == 1
        and chunk["metadata"]["paragraph_end"] == 1
        for chunk in chunks
    )
