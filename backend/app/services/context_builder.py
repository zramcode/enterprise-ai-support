from typing import Any


def build_context(
    retrieved_chunks: list[dict[str, Any]],
    max_chunks: int = 5,
    max_context_chars: int = 6000,
) -> tuple[str, list[dict[str, Any]]]:
    """
    Deduplicate retrieved chunks and assemble them into a single
    context string, respecting a maximum chunk count and character budget.
    """
    if max_chunks < 1:
        raise ValueError("max_chunks must be greater than zero.")
    if max_context_chars < 1:
        raise ValueError("max_context_chars must be greater than zero.")

    selected_chunks: list[dict[str, Any]] = []
    seen_content: set[str] = set()
    context_parts: list[str] = []
    total_chars = 0
    separator = "\n\n---\n\n"

    for chunk in retrieved_chunks:
        if len(selected_chunks) >= max_chunks:
            break

        content = (chunk.get("content") or "").strip()
        if not content:
            continue

        normalized_content = " ".join(content.lower().split())
        if normalized_content in seen_content:
            continue

        document_title = chunk.get("document_title") or "Unknown Document"
        section_title = chunk.get("section_title") or "General"
        entry = (
            f"Document: {document_title}\n"
            f"Section: {section_title}\n"
            f"Content:\n{content}"
        )

        added_length = len(entry) + (len(separator) if context_parts else 0)
        if total_chars + added_length > max_context_chars:
            # Skip rather than truncate — a cut-off chunk can mislead the LLM.
            continue

        seen_content.add(normalized_content)
        context_parts.append(entry)
        selected_chunks.append(chunk)
        total_chars += added_length
       
    context = separator.join(context_parts)
    return context, selected_chunks