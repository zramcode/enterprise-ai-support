from app.config import PROJECT_ROOT
from app.services.chunking import text_splitter
KNOWLEDGE_BASE_DIR = (
    PROJECT_ROOT / "data" / "knowledge_base"
).resolve()


def load_and_splitt_document(source_path : str) -> list[str] :
    """
    Read a TXT document and split it into chunks.
    Only files inside the knowledge_base directory are allowed.
    """

    file_path = (PROJECT_ROOT / source_path).resolve()

    if not file_path.is_relative_to(KNOWLEDGE_BASE_DIR):
        raise ValueError("File path is outside the knowledge base directory")

    if file_path.suffix.lower() != ".txt":
        raise ValueError("Only TXT files are supported at this stage")

    if not file_path.is_file():
        raise FileNotFoundError(f"Document not found: {source_path}")

    text = file_path.read_text(encoding="utf-8")

    return text_splitter(
        text=text,
        chunk_size=500,
        chunk_overlap=80,
        )