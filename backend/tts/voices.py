"""Voice catalog exposed by the API."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class VoiceSpec:
    id: str
    name: str
    gender: str
    language: str
    language_label: str
    provider: str
    type: str = "Neural"
    styles: tuple[str, ...] = ("General",)
    sample_text: str = "Hello, I am your virtual narrator. I can bring your text to life."

    @property
    def label(self) -> str:
        return f"{self.name} ({self.gender})"


# Speaking styles supported by Microsoft Azure / edge-tts neural voices.
GLOBAL_STYLES = (
    "General",
    "Cheerful",
    "Sad",
    "Angry",
    "Excited",
    "Friendly",
    "Hopeful",
    "Newscast",
    "Customerservice",
    "Chat",
    "Whispering",
)


VOICES: tuple[VoiceSpec, ...] = (
    # English (US) - edge-tts
    VoiceSpec(
        id="en-US-JennyNeural",
        name="Jenny",
        gender="Female",
        language="en-US",
        language_label="English (US)",
        provider="edge",
        styles=("General", "Cheerful", "Friendly", "Customerservice", "Chat", "Newscast"),
    ),
    VoiceSpec(
        id="en-US-GuyNeural",
        name="Guy",
        gender="Male",
        language="en-US",
        language_label="English (US)",
        provider="edge",
        styles=("General", "Newscast", "Cheerful", "Sad", "Hopeful"),
    ),
    VoiceSpec(
        id="en-US-AriaNeural",
        name="Aria",
        gender="Female",
        language="en-US",
        language_label="English (US)",
        provider="edge",
        styles=(
            "General",
            "Cheerful",
            "Friendly",
            "Newscast",
            "Customerservice",
            "Chat",
            "Excited",
            "Hopeful",
            "Sad",
        ),
    ),
    VoiceSpec(
        id="en-US-DavisNeural",
        name="Davis",
        gender="Male",
        language="en-US",
        language_label="English (US)",
        provider="edge",
        styles=("General", "Chat", "Excited", "Friendly", "Hopeful", "Sad", "Angry", "Whispering"),
    ),
    # English (UK) - edge-tts
    VoiceSpec(
        id="en-GB-SoniaNeural",
        name="Sonia",
        gender="Female",
        language="en-GB",
        language_label="English (UK)",
        provider="edge",
        styles=("General", "Cheerful", "Sad"),
    ),
    VoiceSpec(
        id="en-GB-RyanNeural",
        name="Ryan",
        gender="Male",
        language="en-GB",
        language_label="English (UK)",
        provider="edge",
        styles=("General",),
    ),
    # Australian
    VoiceSpec(
        id="en-AU-NatashaNeural",
        name="Natasha",
        gender="Female",
        language="en-AU",
        language_label="English (Australia)",
        provider="edge",
        styles=("General",),
    ),
    # Spanish, French, German for breadth
    VoiceSpec(
        id="es-ES-ElviraNeural",
        name="Elvira",
        gender="Female",
        language="es-ES",
        language_label="Spanish (Spain)",
        provider="edge",
        sample_text="Hola, soy tu narradora virtual. Puedo dar vida a tu texto.",
    ),
    VoiceSpec(
        id="fr-FR-DeniseNeural",
        name="Denise",
        gender="Female",
        language="fr-FR",
        language_label="French (France)",
        provider="edge",
        sample_text="Bonjour, je suis votre narratrice virtuelle.",
    ),
    VoiceSpec(
        id="de-DE-KatjaNeural",
        name="Katja",
        gender="Female",
        language="de-DE",
        language_label="German (Germany)",
        provider="edge",
        sample_text="Hallo, ich bin Ihre virtuelle Erzaehlerin.",
    ),
    # Local Kokoro fallbacks
    VoiceSpec(
        id="kokoro:bf_emma",
        name="Emma",
        gender="Female",
        language="en-GB",
        language_label="English (UK)",
        provider="kokoro",
        type="Neural (Offline)",
        styles=("General",),
    ),
    VoiceSpec(
        id="kokoro:bm_george",
        name="George",
        gender="Male",
        language="en-GB",
        language_label="English (UK)",
        provider="kokoro",
        type="Neural (Offline)",
        styles=("General",),
    ),
    VoiceSpec(
        id="kokoro:bf_alice",
        name="Alice",
        gender="Female",
        language="en-GB",
        language_label="English (UK)",
        provider="kokoro",
        type="Neural (Offline)",
        styles=("General",),
    ),
    VoiceSpec(
        id="kokoro:bm_fable",
        name="Fable",
        gender="Male",
        language="en-GB",
        language_label="English (UK)",
        provider="kokoro",
        type="Neural (Offline)",
        styles=("General",),
    ),
    VoiceSpec(
        id="kokoro:bm_lewis",
        name="Lewis",
        gender="Male",
        language="en-GB",
        language_label="English (UK)",
        provider="kokoro",
        type="Neural (Offline)",
        styles=("General",),
    ),
)


_VOICES_BY_ID = {v.id: v for v in VOICES}


def get_voice(voice_id: str) -> VoiceSpec | None:
    return _VOICES_BY_ID.get(voice_id)


def default_voice() -> VoiceSpec:
    return _VOICES_BY_ID["en-US-JennyNeural"]


def languages() -> list[dict]:
    seen: dict[str, str] = {}
    for v in VOICES:
        if v.language not in seen:
            seen[v.language] = v.language_label
    return [{"code": code, "label": label} for code, label in seen.items()]
