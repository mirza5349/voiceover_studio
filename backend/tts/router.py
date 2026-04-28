"""Routes TTS requests to the right provider and post-processes audio."""

from __future__ import annotations

import io
from pathlib import Path
from typing import Tuple

from .voices import VoiceSpec


_QUALITY_BITRATES = {
    "Low (96 kbps)": "96k",
    "Medium (192 kbps)": "192k",
    "High (320 kbps)": "320k",
}


def quality_to_bitrate(quality: str) -> str:
    return _QUALITY_BITRATES.get(quality, "192k")


def _has_ffmpeg() -> bool:
    import shutil

    return shutil.which("ffmpeg") is not None or shutil.which("avconv") is not None


def _bytes_format(data: bytes) -> str:
    if data[:3] == b"ID3" or (len(data) > 1 and data[0] == 0xFF and (data[1] & 0xE0) == 0xE0):
        return "mp3"
    if data[:4] == b"RIFF" and data[8:12] == b"WAVE":
        return "wav"
    return "unknown"


def _reencode(data: bytes, source_format: str, target_format: str, bitrate: str) -> bytes:
    """Re-encode audio bytes between mp3 and wav using pydub when ffmpeg is available."""
    if source_format == target_format and target_format == "wav":
        return data
    if source_format == target_format == "mp3":
        return data

    try:
        from pydub import AudioSegment  # type: ignore
    except ImportError:
        return data

    if not _has_ffmpeg():
        # TODO: surface this once via the API so the UI can show a one-time toast.
        return data

    seg = AudioSegment.from_file(io.BytesIO(data), format=source_format)
    out = io.BytesIO()
    if target_format == "wav":
        seg.export(out, format="wav")
    else:
        seg.export(out, format="mp3", bitrate=bitrate)
    out.seek(0)
    return out.read()


def synthesize(
    *,
    text: str,
    voice: VoiceSpec,
    speed: float,
    pitch: float,
    volume: float,
    speaking_style: str,
    audio_format: str,
    quality: str,
    output_path: Path,
) -> Tuple[Path, str]:
    """Generate audio with the best available provider, save to disk, return path."""
    audio_format = audio_format.lower()
    bitrate = quality_to_bitrate(quality)

    raw: bytes = b""
    used_provider = voice.provider

    if voice.provider == "edge":
        try:
            from . import edge_provider

            raw = edge_provider.synthesize(
                text=text,
                voice=voice,
                speed=speed,
                pitch=pitch,
                volume=volume,
                speaking_style=speaking_style,
            )
        except Exception as exc:
            try:
                from . import kokoro_provider

                raw = kokoro_provider.synthesize(
                    text=text,
                    voice=voice,
                    speed=speed,
                    pitch=pitch,
                    volume=volume,
                    speaking_style=speaking_style,
                )
                used_provider = "kokoro"
            except Exception:
                raise RuntimeError(f"TTS generation failed: {exc}") from exc
    else:
        from . import kokoro_provider

        raw = kokoro_provider.synthesize(
            text=text,
            voice=voice,
            speed=speed,
            pitch=pitch,
            volume=volume,
            speaking_style=speaking_style,
        )

    source_format = _bytes_format(raw)
    if source_format == "unknown":
        source_format = "mp3" if used_provider == "edge" else "wav"

    final_bytes = _reencode(raw, source_format, audio_format, bitrate)

    if output_path.suffix.lower().lstrip(".") != audio_format:
        output_path = output_path.with_suffix(f".{audio_format}")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "wb") as fh:
        fh.write(final_bytes)
    return output_path, used_provider
