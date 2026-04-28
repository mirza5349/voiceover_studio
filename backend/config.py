"""Runtime configuration for the Voiceover Studio backend."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


def _env_path(name: str, default: Path) -> Path:
    raw = os.environ.get(name)
    if raw:
        return Path(raw).expanduser()
    return default


def _env_int(name: str, default: int) -> int:
    raw = os.environ.get(name)
    if raw and raw.isdigit():
        return int(raw)
    return default


def _env_float(name: str, default: float) -> float:
    raw = os.environ.get(name)
    if raw is None:
        return default
    try:
        return float(raw)
    except ValueError:
        return default


@dataclass(frozen=True)
class Settings:
    storage_dir: Path
    outputs_dir: Path
    previews_dir: Path
    db_path: Path
    quota_gb: float
    max_chars: int
    host: str
    port: int
    public_base_url: str | None
    frontend_dist: Path


def _build() -> Settings:
    storage_dir = _env_path("VOICEOVER_STORAGE_DIR", Path.home() / ".sybrotix-voice-studio")
    outputs_dir = storage_dir / "outputs"
    previews_dir = storage_dir / "previews"
    db_path = storage_dir / "library.db"
    repo_root = Path(__file__).resolve().parent.parent
    frontend_dist = repo_root / "frontend" / "dist"

    return Settings(
        storage_dir=storage_dir,
        outputs_dir=outputs_dir,
        previews_dir=previews_dir,
        db_path=db_path,
        quota_gb=_env_float("VOICEOVER_STORAGE_QUOTA_GB", 10.0),
        max_chars=_env_int("VOICEOVER_MAX_CHARS", 5000),
        host=os.environ.get("VOICEOVER_HOST", "127.0.0.1"),
        port=_env_int("VOICEOVER_PORT", 7860),
        public_base_url=os.environ.get("VOICEOVER_PUBLIC_BASE_URL"),
        frontend_dist=frontend_dist,
    )


SETTINGS = _build()


def ensure_dirs() -> None:
    SETTINGS.storage_dir.mkdir(parents=True, exist_ok=True)
    SETTINGS.outputs_dir.mkdir(parents=True, exist_ok=True)
    SETTINGS.previews_dir.mkdir(parents=True, exist_ok=True)
