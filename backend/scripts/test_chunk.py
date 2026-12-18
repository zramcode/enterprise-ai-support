
from pathlib import Path

from app.services.chunking import build_chunks
from app.services.document_parser import extract_document_structure
from app.config import settings

PROJECT_ROOT = Path(__file__).resolve().parents[2]

file_path = (
    PROJECT_ROOT
    / "data"
    / "knowledge_base"
    / "python1.pdf"
)

blocks = extract_document_structure(file_path)

if not blocks:
            raise ValueError(
                "No readable text found in the uploaded file."
            )
for block in blocks:
    print(f"block : {block}")

chunks = build_chunks(
                blocks=blocks,
                chunk_size=settings.CHUNK_SIZE,
                chunk_overlap=settings.CHUNK_OVERLAP,
            )

if not chunks:
            raise ValueError(
                "No chunks were generated."
            )


print(f"Total chunks: {len(chunks)}")
print(file_path)
for index, chunk in enumerate(chunks):
    print(f"\n--- Chunk {index} ---")
    print(f"Characters: {len(chunk['content'])}")
    print(chunk)
