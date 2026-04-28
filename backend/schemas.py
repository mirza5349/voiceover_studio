"""Pydantic request/response schemas."""

from __future__ import annotations

import json
from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, Field, field_validator

from .models import Audio


GenerateMode = Literal["single", "multiple"]


class GenerateRequest(BaseModel):
    text: str
    mode: GenerateMode = "multiple"
    language: str = "en-US"
    voice: str
    speakingStyle: str = "General"
    speed: float = Field(default=1.0, ge=0.25, le=3.0)
    pitch: float = Field(default=0.0, ge=-24, le=24)
    volume: float = Field(default=1.0, ge=0.0, le=2.0)
    format: Literal["mp3", "wav"] = "mp3"
    quality: str = "High (320 kbps)"
    addPauseBetweenParagraphs: bool = True
    title: Optional[str] = None

    @field_validator("text")
    @classmethod
    def _strip_text(cls, v: str) -> str:
        return v


class AudioOut(BaseModel):
    id: str
    title: str
    voice: str
    voiceLabel: str
    language: str
    speakingStyle: str
    speed: float
    pitch: float
    volume: float
    duration: float
    format: str
    quality: str
    audioUrl: str
    fileName: str
    fileSize: int
    waveform: list[float]
    createdAt: datetime
    updatedAt: datetime

    @classmethod
    def from_model(cls, audio: Audio, audio_url: str) -> "AudioOut":
        try:
            peaks = json.loads(audio.waveform_json or "[]")
        except json.JSONDecodeError:
            peaks = []
        return cls(
            id=audio.id,
            title=audio.title,
            voice=audio.voice,
            voiceLabel=audio.voice_label or audio.voice,
            language=audio.language,
            speakingStyle=audio.speaking_style,
            speed=audio.speed,
            pitch=audio.pitch,
            volume=audio.volume,
            duration=audio.duration,
            format=audio.audio_format,
            quality=audio.quality,
            audioUrl=audio_url,
            fileName=audio.file_name,
            fileSize=audio.file_size,
            waveform=peaks,
            createdAt=audio.created_at,
            updatedAt=audio.updated_at,
        )


class AudioPatchRequest(BaseModel):
    title: Optional[str] = None


class ExportAllRequest(BaseModel):
    ids: Optional[list[str]] = None


class StorageInfo(BaseModel):
    usedBytes: int
    quotaBytes: int


class VoiceOption(BaseModel):
    id: str
    name: str
    label: str
    gender: str
    language: str
    languageLabel: str
    provider: str
    type: str
    styles: list[str]
    sampleText: str


class VoicesResponse(BaseModel):
    voices: list[VoiceOption]
    languages: list[dict]
    speakingStyles: list[str]


class GenerateResponse(BaseModel):
    audios: list[AudioOut]
