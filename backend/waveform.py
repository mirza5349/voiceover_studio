"""Decode audio files into a small peak array for the UI waveform."""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np

PEAKS = 96


def _decode(path: Path) -> tuple[np.ndarray, int]:
    """Decode audio to a mono float32 numpy array. Tries soundfile then pydub."""
    suffix = path.suffix.lower()
    if suffix == ".wav":
        try:
            import soundfile as sf

            data, sr = sf.read(str(path), always_2d=False)
            if hasattr(data, "ndim") and data.ndim == 2:
                data = data.mean(axis=1)
            return np.asarray(data, dtype=np.float32), int(sr)
        except Exception:
            pass

    try:
        from pydub import AudioSegment

        seg = AudioSegment.from_file(str(path))
        samples = np.array(seg.get_array_of_samples(), dtype=np.float32)
        if seg.channels and seg.channels > 1:
            samples = samples.reshape((-1, seg.channels)).mean(axis=1)
        max_val = float(1 << (8 * seg.sample_width - 1))
        if max_val > 0:
            samples = samples / max_val
        return samples, int(seg.frame_rate)
    except Exception:
        return np.zeros(0, dtype=np.float32), 24000


def compute(path: str | Path, peaks: int = PEAKS) -> tuple[list[float], float]:
    p = Path(path)
    samples, sr = _decode(p)
    if samples.size == 0 or sr <= 0:
        return [0.0] * peaks, 0.0

    duration = float(samples.size) / float(sr)
    bucket = max(1, int(math.ceil(samples.size / peaks)))
    out: list[float] = []
    for i in range(peaks):
        start = i * bucket
        end = min(samples.size, start + bucket)
        if start >= end:
            out.append(0.0)
            continue
        chunk = samples[start:end]
        out.append(float(np.max(np.abs(chunk))))

    max_peak = max(out) or 1.0
    out = [round(v / max_peak, 4) for v in out]
    return out, duration
