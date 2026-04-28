"""POST /api/tts/generate - synthesize one or many audios from input text."""

from __future__ import annotations

import io
import json
from datetime import datetime
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from .. import storage, waveform
from ..config import SETTINGS
from ..db import get_session
from ..models import Audio
from ..schemas import AudioOut, GenerateRequest, GenerateResponse
from ..tts import router as tts_router
from ..tts.text import clean_text, make_title, split_paragraphs
from ..tts.voices import get_voice

router = APIRouter()


def _join_segments_with_pause(segments: list[bytes], audio_format: str, pause_ms: int) -> bytes:
    """Concatenate generated audio chunks adding a silent gap between them."""
    if len(segments) <= 1:
        return segments[0] if segments else b""

    try:
        from pydub import AudioSegment  # type: ignore
    except ImportError:
        return b"".join(segments)

    src_format = "mp3" if audio_format == "mp3" else "wav"
    pieces = []
    for s in segments:
        try:
            pieces.append(AudioSegment.from_file(io.BytesIO(s), format=src_format))
        except Exception:
            pieces.append(AudioSegment.from_file(io.BytesIO(s)))
    if not pieces:
        return b""
    combined = pieces[0]
    silence = AudioSegment.silent(duration=pause_ms, frame_rate=combined.frame_rate)
    for p in pieces[1:]:
        combined = combined + silence + p

    out = io.BytesIO()
    if audio_format == "wav":
        combined.export(out, format="wav")
    else:
        combined.export(out, format="mp3", bitrate="320k")
    out.seek(0)
    return out.read()


@router.post("/generate", response_model=GenerateResponse)
def generate(
    req: GenerateRequest,
    request: Request,
    db: Session = Depends(get_session),
) -> GenerateResponse:
    cleaned = clean_text(req.text)
    if not cleaned:
        raise HTTPException(status_code=400, detail="Text is required.")
    if len(cleaned) > SETTINGS.max_chars:
        raise HTTPException(
            status_code=400,
            detail=f"Text exceeds the {SETTINGS.max_chars} character limit.",
        )

    voice = get_voice(req.voice)
    if voice is None:
        raise HTTPException(status_code=400, detail=f"Unknown voice '{req.voice}'.")

    paragraphs = split_paragraphs(cleaned) or [cleaned]

    if req.mode == "multiple":
        units = paragraphs
    else:
        units = [cleaned]

    saved: list[Audio] = []
    try:
        for unit in units:
            title = req.title or make_title(unit)
            out_path = storage.new_output_path(title, req.format)

            if req.mode == "single" and req.addPauseBetweenParagraphs and len(paragraphs) > 1:
                # Render each paragraph separately, then concatenate with silence so the
                # final track has natural pauses between blocks.
                segments: list[bytes] = []
                for paragraph in paragraphs:
                    chunk_path = out_path.with_suffix(out_path.suffix + ".part")
                    final_chunk_path, _ = tts_router.synthesize(
                        text=paragraph,
                        voice=voice,
                        speed=req.speed,
                        pitch=req.pitch,
                        volume=req.volume,
                        speaking_style=req.speakingStyle,
                        audio_format=req.format,
                        quality=req.quality,
                        output_path=chunk_path,
                    )
                    with open(final_chunk_path, "rb") as fh:
                        segments.append(fh.read())
                    storage.remove_file_quietly(final_chunk_path)

                merged = _join_segments_with_pause(segments, req.format, pause_ms=800)
                final_path = out_path
                final_path.parent.mkdir(parents=True, exist_ok=True)
                with open(final_path, "wb") as fh:
                    fh.write(merged)
            else:
                final_path, _ = tts_router.synthesize(
                    text=unit,
                    voice=voice,
                    speed=req.speed,
                    pitch=req.pitch,
                    volume=req.volume,
                    speaking_style=req.speakingStyle,
                    audio_format=req.format,
                    quality=req.quality,
                    output_path=out_path,
                )

            peaks, duration = waveform.compute(final_path)
            size = Path(final_path).stat().st_size

            audio = Audio(
                title=title,
                input_text=unit,
                voice=voice.id,
                voice_label=voice.label,
                language=voice.language,
                speaking_style=req.speakingStyle,
                speed=req.speed,
                pitch=req.pitch,
                volume=req.volume,
                audio_format=req.format,
                quality=req.quality,
                add_pause_between_paragraphs=1 if req.addPauseBetweenParagraphs else 0,
                duration=duration,
                file_name=Path(final_path).name,
                file_path=str(final_path),
                file_size=size,
                waveform_json=json.dumps(peaks),
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow(),
            )
            db.add(audio)
            db.flush()
            saved.append(audio)
    except Exception as exc:
        for a in saved:
            storage.remove_file_quietly(a.file_path)
        raise HTTPException(status_code=500, detail=f"Generation failed: {exc}") from exc

    db.commit()
    out = [
        AudioOut.from_model(a, storage.public_url_for(a.file_name, request))
        for a in saved
    ]
    return GenerateResponse(audios=out)
