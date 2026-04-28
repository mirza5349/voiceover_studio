"""Audio library endpoints: list, get, patch, delete, download, export-all."""

from __future__ import annotations

import io
import zipfile
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from fastapi.responses import FileResponse, StreamingResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import storage
from ..db import get_session
from ..models import Audio
from ..schemas import AudioOut, AudioPatchRequest, ExportAllRequest, StorageInfo

router = APIRouter()


def _serialize(audio: Audio, request: Request) -> AudioOut:
    return AudioOut.from_model(audio, storage.public_url_for(audio.file_name, request))


@router.get("", response_model=list[AudioOut])
def list_audios(
    request: Request,
    sort: str = Query(default="newest"),
    db: Session = Depends(get_session),
) -> list[AudioOut]:
    stmt = select(Audio)
    if sort == "oldest":
        stmt = stmt.order_by(Audio.created_at.asc())
    elif sort == "title":
        stmt = stmt.order_by(Audio.title.asc())
    else:
        stmt = stmt.order_by(Audio.created_at.desc())
    rows = db.execute(stmt).scalars().all()
    return [_serialize(r, request) for r in rows]


@router.get("/storage", response_model=StorageInfo)
def storage_info() -> StorageInfo:
    return StorageInfo(
        usedBytes=storage.storage_used_bytes(),
        quotaBytes=storage.quota_bytes(),
    )


@router.get("/{audio_id}", response_model=AudioOut)
def get_audio(audio_id: str, request: Request, db: Session = Depends(get_session)) -> AudioOut:
    audio = db.get(Audio, audio_id)
    if audio is None:
        raise HTTPException(status_code=404, detail="Audio not found.")
    return _serialize(audio, request)


@router.patch("/{audio_id}", response_model=AudioOut)
def patch_audio(
    audio_id: str,
    payload: AudioPatchRequest,
    request: Request,
    db: Session = Depends(get_session),
) -> AudioOut:
    audio = db.get(Audio, audio_id)
    if audio is None:
        raise HTTPException(status_code=404, detail="Audio not found.")
    if payload.title is not None:
        new_title = payload.title.strip()
        if not new_title:
            raise HTTPException(status_code=400, detail="Title cannot be empty.")
        audio.title = new_title[:120]
    db.commit()
    db.refresh(audio)
    return _serialize(audio, request)


@router.delete("/{audio_id}", status_code=204)
def delete_audio(audio_id: str, db: Session = Depends(get_session)) -> None:
    audio = db.get(Audio, audio_id)
    if audio is None:
        raise HTTPException(status_code=404, detail="Audio not found.")
    storage.remove_file_quietly(audio.file_path)
    db.delete(audio)
    db.commit()


@router.get("/{audio_id}/download")
def download_audio(audio_id: str, db: Session = Depends(get_session)) -> FileResponse:
    audio = db.get(Audio, audio_id)
    if audio is None:
        raise HTTPException(status_code=404, detail="Audio not found.")
    path = Path(audio.file_path)
    if not path.exists():
        raise HTTPException(status_code=410, detail="Audio file is missing.")
    media_type = "audio/mpeg" if audio.audio_format == "mp3" else "audio/wav"
    safe_title = storage.safe_filename(audio.title) or "voiceover"
    filename = f"{safe_title}.{audio.audio_format}"
    return FileResponse(
        path,
        media_type=media_type,
        filename=filename,
    )


@router.post("/export-all")
def export_all(
    payload: Optional[ExportAllRequest] = None,
    db: Session = Depends(get_session),
) -> StreamingResponse:
    ids = payload.ids if payload else None
    stmt = select(Audio).order_by(Audio.created_at.desc())
    if ids:
        stmt = stmt.where(Audio.id.in_(ids))
    rows = db.execute(stmt).scalars().all()
    if not rows:
        raise HTTPException(status_code=404, detail="No audios to export.")

    used: dict[str, int] = {}

    def _stream():
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, mode="w", compression=zipfile.ZIP_DEFLATED) as zf:
            for row in rows:
                path = Path(row.file_path)
                if not path.exists():
                    continue
                base = storage.safe_filename(row.title) or "voiceover"
                ext = row.audio_format
                count = used.get(base, 0)
                used[base] = count + 1
                name = f"{base}.{ext}" if count == 0 else f"{base}-{count + 1}.{ext}"
                zf.write(path, arcname=name)
        buf.seek(0)
        yield buf.read()

    headers = {"Content-Disposition": 'attachment; filename="voiceover-studio-export.zip"'}
    return StreamingResponse(_stream(), media_type="application/zip", headers=headers)
