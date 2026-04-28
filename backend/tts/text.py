"""Text normalization, paragraph splitting and SSML construction."""

from __future__ import annotations

import re
from html import escape
from typing import Iterable

from .voices import VoiceSpec


_PARAGRAPH_SPLIT_RE = re.compile(r"\n\s*\n+")
_TITLE_RE = re.compile(r"[A-Za-z0-9]+")


def clean_text(text: str) -> str:
    if not text:
        return ""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    lines = [re.sub(r"[ \t]+", " ", line).strip() for line in text.split("\n")]
    return "\n".join(lines).strip()


def split_paragraphs(text: str) -> list[str]:
    text = clean_text(text)
    if not text:
        return []
    parts = [p.strip() for p in _PARAGRAPH_SPLIT_RE.split(text)]
    return [p for p in parts if p]


def make_title(text: str, fallback: str = "Voiceover", max_words: int = 5) -> str:
    if not text:
        return fallback
    words = _TITLE_RE.findall(text)
    if not words:
        return fallback
    title = " ".join(words[:max_words])
    return title[:48].strip() or fallback


def speed_to_rate(speed: float) -> str:
    pct = round((float(speed) - 1.0) * 100)
    pct = max(-50, min(100, pct))
    return f"{pct:+d}%"


def pitch_to_ssml(pitch_semitones: float) -> str:
    """Approximate semitones as Hz for prosody pitch."""
    pct = max(-50, min(50, round(float(pitch_semitones) / 12.0 * 50)))
    return f"{pct:+d}%"


def volume_to_ssml(volume: float) -> str:
    pct = round((float(volume) - 1.0) * 100)
    pct = max(-90, min(50, pct))
    return f"{pct:+d}%"


def build_ssml(
    units: Iterable[str],
    voice: VoiceSpec,
    *,
    speed: float,
    pitch: float,
    volume: float,
    speaking_style: str,
    add_pause_between_paragraphs: bool,
) -> str:
    parts = list(units)
    if not parts:
        return ""

    rate = speed_to_rate(speed)
    pitch_attr = pitch_to_ssml(pitch)
    volume_attr = volume_to_ssml(volume)

    style = (speaking_style or "General").strip()
    use_style = style and style.lower() != "general" and style in voice.styles

    inner_chunks: list[str] = []
    for index, unit in enumerate(parts):
        body = escape(unit)
        body = body.replace("\n", '<break time="350ms"/>')
        chunk = body
        if use_style:
            chunk = (
                f'<mstts:express-as style="{escape(style.lower())}">{chunk}</mstts:express-as>'
            )
        inner_chunks.append(chunk)
        if add_pause_between_paragraphs and index != len(parts) - 1:
            inner_chunks.append('<break time="800ms"/>')

    inner = "".join(inner_chunks)
    prosody = (
        f'<prosody rate="{rate}" pitch="{pitch_attr}" volume="{volume_attr}">{inner}</prosody>'
    )

    return (
        '<speak version="1.0" '
        'xmlns="http://www.w3.org/2001/10/synthesis" '
        'xmlns:mstts="https://www.w3.org/2001/mstts" '
        f'xml:lang="{voice.language}">'
        f'<voice name="{voice.id}">{prosody}</voice>'
        "</speak>"
    )
