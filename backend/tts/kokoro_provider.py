"""Offline Kokoro TTS provider used as a fallback when edge-tts is unavailable."""

from __future__ import annotations

import io
import math
import re
from typing import Optional

import numpy as np

from .voices import VoiceSpec


_pipeline = None
_SAMPLE_RATE_OUT = 24000


class KokoroError(RuntimeError):
    pass


def _resample(audio: np.ndarray, orig_sr: int, target_sr: int) -> np.ndarray:
    if orig_sr == target_sr:
        return audio
    from scipy import signal as scipy_signal

    g = math.gcd(target_sr, orig_sr)
    return scipy_signal.resample_poly(audio, target_sr // g, orig_sr // g)


def _get_pipeline(lang_code: str = "b"):
    global _pipeline
    if _pipeline is None:
        try:
            from kokoro import KPipeline  # type: ignore
        except ImportError as exc:  # pragma: no cover
            raise KokoroError("kokoro is not installed") from exc
        _pipeline = KPipeline(lang_code=lang_code)
    return _pipeline


def _kokoro_voice_name(voice: VoiceSpec) -> str:
    if voice.id.startswith("kokoro:"):
        return voice.id.split(":", 1)[1]
    return voice.id


def _shift_pitch(audio: np.ndarray, sr: int, semitones: float) -> np.ndarray:
    if abs(semitones) < 1e-3:
        return audio
    try:
        import librosa

        return librosa.effects.pitch_shift(audio.astype(np.float32), sr=sr, n_steps=float(semitones))
    except Exception:
        return audio


def synthesize(
    text: str,
    voice: VoiceSpec,
    *,
    speed: float = 1.0,
    pitch: float = 0.0,
    volume: float = 1.0,
    speaking_style: str = "General",
) -> bytes:
    """Returns a WAV byte payload (16-bit PCM, 24kHz)."""
    pipeline = _get_pipeline("b" if voice.language.lower().startswith("en-gb") else "a")
    voice_name = _kokoro_voice_name(voice)

    # Kokoro doesn't support neural styles, only the speed parameter natively.
    # TODO: expose richer controls if Kokoro adds them.
    audio_chunks: list[np.ndarray] = []
    speed_clamped = max(0.5, min(2.0, float(speed)))
    paragraphs = re.split(r"\n\s*\n+", text.strip())
    silence = np.zeros(int(_SAMPLE_RATE_OUT * 0.6), dtype=np.float32)
    for idx, paragraph in enumerate(paragraphs):
        chunk_audio: list[np.ndarray] = []
        for (_, _, segment) in pipeline(paragraph, voice=voice_name, speed=speed_clamped):
            if segment is None:
                continue
            arr = segment.numpy() if hasattr(segment, "numpy") else np.asarray(segment)
            chunk_audio.append(arr.astype(np.float32))
        if chunk_audio:
            audio_chunks.append(np.concatenate(chunk_audio))
            if idx != len(paragraphs) - 1:
                audio_chunks.append(silence)

    if not audio_chunks:
        raise KokoroError("Kokoro produced no audio")

    audio = np.concatenate(audio_chunks)
    audio = _shift_pitch(audio, _SAMPLE_RATE_OUT, pitch)

    if abs(volume - 1.0) > 1e-3:
        audio = audio * float(volume)

    audio = np.clip(audio, -1.0, 1.0)
    int16 = (audio * 32767.0).astype(np.int16)

    import soundfile as sf

    buf = io.BytesIO()
    sf.write(buf, int16, _SAMPLE_RATE_OUT, format="WAV", subtype="PCM_16")
    buf.seek(0)
    return buf.read()
