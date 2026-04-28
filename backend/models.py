"""Database models for generated audio metadata."""

from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import DateTime, Float, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from .db import Base


def _new_id() -> str:
    return uuid.uuid4().hex


class Audio(Base):
    __tablename__ = "audios"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=_new_id)
    # TODO: tie to auth once authentication is added.
    user_id: Mapped[str | None] = mapped_column(String(64), nullable=True, default=None)
    title: Mapped[str] = mapped_column(String(255), default="Voiceover")
    input_text: Mapped[str] = mapped_column(Text, default="")
    voice: Mapped[str] = mapped_column(String(128), default="")
    voice_label: Mapped[str] = mapped_column(String(128), default="")
    language: Mapped[str] = mapped_column(String(32), default="en-US")
    speaking_style: Mapped[str] = mapped_column(String(64), default="General")
    speed: Mapped[float] = mapped_column(Float, default=1.0)
    pitch: Mapped[float] = mapped_column(Float, default=0.0)
    volume: Mapped[float] = mapped_column(Float, default=1.0)
    audio_format: Mapped[str] = mapped_column(String(8), default="mp3")
    quality: Mapped[str] = mapped_column(String(32), default="High (320 kbps)")
    add_pause_between_paragraphs: Mapped[int] = mapped_column(Integer, default=1)
    duration: Mapped[float] = mapped_column(Float, default=0.0)
    file_name: Mapped[str] = mapped_column(String(255), default="")
    file_path: Mapped[str] = mapped_column(Text, default="")
    file_size: Mapped[int] = mapped_column(Integer, default=0)
    waveform_json: Mapped[str] = mapped_column(Text, default="[]")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )
