"""edge-tts provider that streams MP3 bytes from Microsoft Edge's neural voices.

`edge_tts.Communicate` accepts plain text only - the rate, pitch and volume
parameters are turned into SSML internally by the library. Sending SSML to
`Communicate` would make the voice read the markup out loud, so we always
forward plain text and use the documented rate / pitch / volume arguments.
"""

from __future__ import annotations

import asyncio

from .voices import VoiceSpec


class EdgeTTSError(RuntimeError):
    pass


def _run(coro):
    try:
        loop = asyncio.get_running_loop()
    except RuntimeError:
        return asyncio.run(coro)
    if loop.is_running():
        raise EdgeTTSError("edge-tts cannot run from inside a running event loop")
    return loop.run_until_complete(coro)


def _rate_arg(speed: float) -> str:
    pct = round((float(speed) - 1.0) * 100)
    pct = max(-50, min(100, pct))
    return f"{pct:+d}%"


def _pitch_arg(pitch_semitones: float) -> str:
    """Map UI pitch (semitones) to edge-tts ``+/-N Hz`` argument."""
    hz = round(float(pitch_semitones) * 8)
    hz = max(-200, min(200, hz))
    return f"{hz:+d}Hz"


def _volume_arg(volume: float) -> str:
    pct = round((float(volume) - 1.0) * 100)
    pct = max(-90, min(50, pct))
    return f"{pct:+d}%"


async def _synthesize_async(
    text: str,
    voice: VoiceSpec,
    *,
    speed: float,
    pitch: float,
    volume: float,
) -> bytes:
    try:
        import edge_tts  # type: ignore
    except ImportError as exc:  # pragma: no cover
        raise EdgeTTSError("edge-tts is not installed") from exc

    communicator = edge_tts.Communicate(
        text=text,
        voice=voice.id,
        rate=_rate_arg(speed),
        pitch=_pitch_arg(pitch),
        volume=_volume_arg(volume),
    )

    chunks: list[bytes] = []
    async for message in communicator.stream():
        if message.get("type") == "audio":
            data = message.get("data")
            if data:
                chunks.append(data)
    if not chunks:
        raise EdgeTTSError("edge-tts returned no audio")
    return b"".join(chunks)


def synthesize(
    text: str,
    voice: VoiceSpec,
    *,
    speed: float = 1.0,
    pitch: float = 0.0,
    volume: float = 1.0,
    speaking_style: str = "General",
) -> bytes:
    # NOTE: edge_tts.Communicate does not currently support neural speaking
    # styles - the style is recorded in the database and exposed in the API
    # but the synthesized audio uses the voice's default style.
    # TODO: switch to a richer Communicate path once edge-tts adds style support.
    return _run(
        _synthesize_async(
            text=text,
            voice=voice,
            speed=speed,
            pitch=pitch,
            volume=volume,
        )
    )
