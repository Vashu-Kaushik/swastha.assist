from __future__ import annotations

import uuid
from pathlib import Path

from fastapi import HTTPException, UploadFile, status

from app.core.config import get_settings

ALLOWED_EXTENSIONS = {".pdf", ".png", ".jpg", ".jpeg", ".webp"}
ALLOWED_IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp"}
ALLOWED_MIME_TYPES = {
    "application/pdf",
    "image/png",
    "image/jpeg",
    "image/webp",
}
ALLOWED_IMAGE_MIME_TYPES = {
    "image/png",
    "image/jpeg",
    "image/webp",
}

MAGIC_SIGNATURES = {
    ".pdf": [b"%PDF"],
    ".png": [b"\x89PNG\r\n\x1a\n"],
    ".jpg": [b"\xff\xd8\xff"],
    ".jpeg": [b"\xff\xd8\xff"],
    ".webp": [b"RIFF"],
}


def _detect_real_format(raw: bytes) -> tuple[str, str] | None:
    """Detect the true file format from magic bytes regardless of renamed extension."""
    if raw.startswith(b"%PDF"):
        return ".pdf", "application/pdf"
    if raw.startswith(b"\x89PNG\r\n\x1a\n"):
        return ".png", "image/png"
    if raw.startswith(b"\xff\xd8\xff"):
        return ".jpg", "image/jpeg"
    if len(raw) >= 12 and raw.startswith(b"RIFF") and raw[8:12] == b"WEBP":
        return ".webp", "image/webp"
    return None


def validate_and_save_private_file(upload: UploadFile) -> tuple[str, str, int]:
    """Validate file bytes against allowlisted safe types and size limit.
    Detects real image/PDF format from magic bytes (handles renamed .png/.jpg/.webp files)
    and saves outside public web roots under a randomized UUID key.
    """
    settings = get_settings()
    orig_name = (upload.filename or "document").strip()
    ext = Path(orig_name).suffix.lower()

    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported file type '{ext}'. Allowed formats: PDF, PNG, JPG, JPEG, WEBP.",
        )

    max_bytes = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
    raw = upload.file.read(max_bytes + 1)
    if len(raw) > max_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File exceeds the {settings.MAX_UPLOAD_SIZE_MB} MB upload limit.",
        )
    if len(raw) < 12:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file appears empty or corrupted.",
        )

    detected = _detect_real_format(raw)
    if not detected:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Could not verify file format. Please upload a valid PDF, PNG, JPG, or WEBP file.",
        )
    real_ext, real_mime = detected

    storage_key = f"{uuid.uuid4().hex}{real_ext}"
    vault_dir = settings.private_storage_path
    target = (vault_dir / storage_key).resolve()
    if vault_dir.resolve() not in target.parents:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid storage path.")

    target.write_bytes(raw)
    return storage_key, real_mime, len(raw)


def validate_and_save_avatar(upload: UploadFile) -> tuple[str, str]:
    """Validate image magic bytes and 5 MB size limit for profile avatars.
    Handles common real-world cases where a valid JPEG/WEBP/PNG photo has a mismatched extension
    (e.g., WhatsApp or downloaded images saved as .png or .jpg).
    """
    settings = get_settings()
    max_bytes = 5 * 1024 * 1024
    raw = upload.file.read(max_bytes + 1)
    if len(raw) > max_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="Profile photo exceeds the 5 MB size limit.",
        )
    if len(raw) < 12:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded image appears empty or corrupted.",
        )

    detected = _detect_real_format(raw)
    if not detected or detected[0] == ".pdf":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unsupported image format. Please upload a valid PNG, JPG, JPEG, or WEBP photo.",
        )
    real_ext, real_mime = detected

    storage_key = f"avatar_{uuid.uuid4().hex}{real_ext}"
    vault_dir = settings.private_storage_path
    target = (vault_dir / storage_key).resolve()
    if vault_dir.resolve() not in target.parents:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid storage path.")

    target.write_bytes(raw)
    return storage_key, real_mime


def read_private_file(storage_key: str) -> bytes:
    settings = get_settings()
    vault_dir = settings.private_storage_path.resolve()
    target = (vault_dir / Path(storage_key).name).resolve()
    if vault_dir not in target.parents or not target.exists():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Stored document not found.")
    return target.read_bytes()


def delete_private_file(storage_key: str) -> None:
    settings = get_settings()
    vault_dir = settings.private_storage_path.resolve()
    target = (vault_dir / Path(storage_key).name).resolve()
    if vault_dir in target.parents and target.exists():
        target.unlink()
