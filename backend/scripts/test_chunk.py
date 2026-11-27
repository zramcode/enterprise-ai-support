
from pathlib import Path

from app.services.chunking import text_splitter


PROJECT_ROOT = Path(__file__).resolve().parents[2]

file_path = (
    PROJECT_ROOT
    / "data"
    / "knowledge_base"
    / "vpn_guide.txt"
)

text = file_path.read_text(encoding="utf-8")

chunks = text_splitter(
    text=text,
    chunk_size=500,
    chunk_overlap=80,
)

print(f"Total chunks: {len(chunks)}")
print(file_path)
for index, chunk in enumerate(chunks):
    print(f"\n--- Chunk {index} ---")
    print(f"Characters: {len(chunk)}")
    print(chunk)
