"""Helpers for safe local file storage and public URLs."""

from __future__ import annotations

import re
import uuid
from pathlib import Path
from typing import Optional

from fastapi import Request

from .config import SETTINGS, ensure_dirs


_UNSAFE_RE = re.compile(r"[^a-zA-Z0-9._-]+")


def safe_filename(name: str, fallback: str = "voiceover") -> str:
    base = _UNSAFE_RE.sub("-", name).strip("-")
    return base or fallback


def new_output_path(title: str, audio_format: str) -> Path:
    ensure_dirs()
    slug = safe_filename(title.lower())[:32] or "voiceover"
    suffix = uuid.uuid4().hex[:8]
    ext = "wav" if audio_format.lower() == "wav" else "mp3"
    return SETTINGS.outputs_dir / f"{slug}-{suffix}.{ext}"


def public_url_for(filename: str, request: Optional[Request] = None) -> str:
    base = SETTINGS.public_base_url
    if not base and request is not None:
        base = str(request.base_url).rstrip("/")
    if not base:
        base = f"http://{SETTINGS.host}:{SETTINGS.port}"
    return f"{base}/files/{filename}"


def storage_used_bytes() -> int:
    ensure_dirs()
    total = 0
    for p in SETTINGS.outputs_dir.glob("*"):
        if p.is_file():
            try:
                total += p.stat().st_size
            except OSError:
                continue
    return total


def quota_bytes() -> int:
    return int(SETTINGS.quota_gb * (1024 ** 3))


def remove_file_quietly(path: str | Path) -> None:
    try:
        Path(path).unlink(missing_ok=True)
    except Exception:
        pass
