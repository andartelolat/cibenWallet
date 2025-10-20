from __future__ import annotations

import mimetypes
import secrets
from pathlib import Path
from typing import Iterable

from flask import current_app
from werkzeug.datastructures import FileStorage
from werkzeug.utils import secure_filename

ALLOWED_MIME_TYPES: dict[str, Iterable[str]] = {
    "application/pdf": {".pdf"},
    "image/png": {".png"},
    "image/jpeg": {".jpg", ".jpeg"},
    "image/gif": {".gif"},
    "image/webp": {".webp"},
    "image/bmp": {".bmp"},
    "image/svg+xml": {".svg"},
}


def allowed_mime(mime_type: str, filename: str) -> bool:
    suffix = Path(filename).suffix.lower()
    if mime_type in ALLOWED_MIME_TYPES and suffix in ALLOWED_MIME_TYPES[mime_type]:
        return True
    guessed_type, _ = mimetypes.guess_type(filename)
    return guessed_type in ALLOWED_MIME_TYPES


def build_user_upload_path(user_id: int, *parts: str) -> Path:
    base = Path(current_app.config["UPLOAD_FOLDER"]) / str(user_id)
    full_path = base.joinpath(*parts)
    full_path.parent.mkdir(parents=True, exist_ok=True)
    return full_path


def save_upload(file: FileStorage, user_id: int, category: str) -> Path:
    safe_name = secure_filename(file.filename or "")
    suffix = Path(safe_name).suffix.lower()
    token = secrets.token_hex(8)
    filename = f"{category}-{token}{suffix}"
    base_dir = Path(current_app.config["UPLOAD_FOLDER"])
    target_dir = base_dir / str(user_id) / category
    target_dir.mkdir(parents=True, exist_ok=True)
    target_path = target_dir / filename
    file.save(target_path)
    return target_path.relative_to(base_dir)
