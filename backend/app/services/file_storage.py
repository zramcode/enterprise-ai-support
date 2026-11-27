from pathlib import Path
from uuid import uuid4

from app.config import PROJECT_ROOT


KNOWLEDGE_BASE_DIR = (
    PROJECT_ROOT / "data" / "knowledge_base"
).resolve()


ALLOWED_EXTENSIONS = {
    ".txt",
    ".pdf",
    ".docx",
}


def save_uploaded_file(
    filename: str,
    content: bytes,
) -> tuple[Path, str]:

    original_name = Path(filename).name
    extension = Path(original_name).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise ValueError(
            f"Unsupported file format: {extension}"
        )

    if not content:
        raise ValueError("Uploaded file is empty.")

    KNOWLEDGE_BASE_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    stored_filename = f"{uuid4().hex}{extension}"

    file_path = KNOWLEDGE_BASE_DIR / stored_filename

    file_path.write_bytes(content)

    relative_path = (
        Path("data")
        / "knowledge_base"
        / stored_filename
    ).as_posix()

    return file_path, relative_path


def delete_stored_file(relative_path: str) -> None:

    file_path = (PROJECT_ROOT / relative_path).resolve()

    if not file_path.is_relative_to(KNOWLEDGE_BASE_DIR):
        raise ValueError("Invalid file path.")

    if file_path.is_file():
        file_path.unlink()