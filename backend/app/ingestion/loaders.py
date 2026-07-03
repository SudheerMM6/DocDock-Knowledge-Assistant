from __future__ import annotations

import hashlib
from pathlib import Path

MAX_UPLOAD_BYTES = 1_000_000
SUPPORTED_UPLOAD_SUFFIXES = {".md", ".txt"}


def load_text_file(path: Path) -> tuple[str, str]:
    text = path.read_text(encoding="utf-8")
    title = path.stem.replace("-", " ").replace("_", " ").title()
    return title, text


class UploadValidationError(ValueError):
    def __init__(self, message: str, status_code: int) -> None:
        super().__init__(message)
        self.status_code = status_code


def extract_uploaded_text(filename: str | None, raw: bytes) -> tuple[str, str]:
    if not filename:
        raise UploadValidationError("filename is required", 400)
    if Path(filename).name != filename:
        raise UploadValidationError("filename must not contain a path", 400)
    suffix = Path(filename).suffix.lower()
    if suffix not in SUPPORTED_UPLOAD_SUFFIXES:
        raise UploadValidationError("supported file types are .md and .txt", 415)
    if not raw:
        raise UploadValidationError("uploaded file is empty", 400)
    if len(raw) > MAX_UPLOAD_BYTES:
        raise UploadValidationError(
            f"uploaded file exceeds the {MAX_UPLOAD_BYTES}-byte limit",
            413,
        )
    if b"\x00" in raw:
        raise UploadValidationError("uploaded file contains binary data", 400)
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise UploadValidationError("uploaded file must be valid UTF-8", 400) from exc
    cleaned = text.strip()
    if not cleaned:
        raise UploadValidationError("uploaded file contains no text", 400)
    return cleaned, hashlib.sha256(cleaned.encode("utf-8")).hexdigest()
