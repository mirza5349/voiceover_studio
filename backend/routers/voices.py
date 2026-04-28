"""Voice catalog and voice preview endpoints."""

from __future__ import annotations

import hashlib

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from ..config import SETTINGS, ensure_dirs
from ..schemas import VoiceOption, VoicesResponse
from ..tts import router as tts_router
from ..tts.voices import GLOBAL_STYLES, VOICES, get_voice, languages

router = APIRouter()


def _voice_to_option(v) -> VoiceOption:
    return VoiceOption(
        id=v.id,
        name=v.name,
        label=v.label,
        gender=v.gender,
        language=v.language,
        languageLabel=v.language_label,
        provider=v.provider,
        type=v.type,
        styles=list(v.styles),
        sampleText=v.sample_text,
    )


@router.get("", response_model=VoicesResponse)
def list_voices() -> VoicesResponse:
    options = [_voice_to_option(v) for v in VOICES]
    return VoicesResponse(
        voices=options,
        languages=languages(),
        speakingStyles=list(GLOBAL_STYLES),
    )


@router.get("/{voice_id}/preview")
def preview_voice(voice_id: str) -> FileResponse:
    voice = get_voice(voice_id)
    if voice is None:
        raise HTTPException(status_code=404, detail="Voice not found.")

    ensure_dirs()
    digest = hashlib.sha1(voice.id.encode("utf-8")).hexdigest()[:12]
    ext = "mp3" if voice.provider == "edge" else "wav"
    cached = SETTINGS.previews_dir / f"{digest}.{ext}"

    if not cached.exists():
        try:
            final, _ = tts_router.synthesize(
                text=voice.sample_text,
                voice=voice,
                speed=1.0,
                pitch=0.0,
                volume=1.0,
                speaking_style="General",
                audio_format=ext,
                quality="Medium (192 kbps)",
                output_path=cached,
            )
            cached = final
        except Exception as exc:
            raise HTTPException(status_code=503, detail=f"Preview unavailable: {exc}") from exc

    media_type = "audio/mpeg" if cached.suffix.lower() == ".mp3" else "audio/wav"
    return FileResponse(cached, media_type=media_type)
