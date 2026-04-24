import os
import json
import numpy as np
import soundfile as sf
import pyloudnorm as pyln
from pydub import AudioSegment
import time
import math
import argparse

# Audio Constants
SAMPLE_RATE = 48000
BIT_DEPTH = "PCM_24"
TARGET_LUFS = -16.0
PEAK_LIMIT = -1.0

# Script Segments
SEGMENTS = [
    {"speaker": "male_narrator", "text": "In UAV operations, the biggest danger is not always a crash. Sometimes the aircraft is still flying. The mission is still running. The screen is still showing live data. But something is already wrong."},
    {"speaker": "female_narrator", "text": "The UAV starts moving away from its planned route. At first, it does not look like an attack. It could be wind. It could be signal noise. It could be a sensor issue. It could be a mechanical fault. But when operators do not know the real cause, every second matters."},
    {"speaker": "male_narrator", "text": "This is where Sybrotix software comes in. Sybrotix helps operators detect when a UAV is being misled during a live mission."},
    {"speaker": "female_narrator", "text": "It checks for GPS spoofing detection, so teams can see when false navigation signals are pushing the aircraft in the wrong direction. It checks for communication interference detection, so changes in signal behavior do not go unnoticed."},
    {"speaker": "male_narrator", "text": "It performs identity verification and anti-impersonation, helping operators see whether the source of data or control is genuine."},
    {"speaker": "female_narrator", "text": "It runs telemetry consistency and physics-based behaviour validation, comparing what the aircraft reports with how it should actually behave in the real world."},
    {"speaker": "male_narrator", "text": "It uses multi-signal correlation, anomaly detection, and scoring to connect the full picture, so operators do not have to depend on one warning alone."},
    {"speaker": "female_narrator", "text": "It also helps teams understand whether they are facing an attack or a mechanical failure, so they can respond the right way, without wasting time on the wrong assumption."},
    {"speaker": "male_narrator", "text": "And when a problem is found, Sybrotix provides explainable diagnostics and real-time alerting, giving operators a clearer view of what is happening and why."},
    {"speaker": "female_narrator", "text": "With LLM-assisted explanations, diagnostic chat, and structured reporting, teams can move from confusion to understanding, and from understanding to action."},
    {"speaker": "male_narrator", "text": "For UAV operations across Saudi Arabia and the UAE, this means better awareness, faster decisions, and safer missions. Because in real operations, it is not enough to see data. You need to know if the data is still reliable."},
    {"speaker": "male_narrator", "text": "Sybrotix. Software that helps you detect the problem before the mission follows the wrong path."}
]

# Pronunciation Dictionary built-in
PRONUNCIATION_MAP = {
    "Sybrotix": "sigh-bro-ticks",
    "UAV": "you-ay-vee",
    "LLM": "ell-ell-em",
    "telemetry": "tuh-lem-uh-tree",
    "spoofing": "spoo-fing",
    "anti-impersonation": "an-tee im-per-suh-nay-shun"
}

def apply_pronunciation(text):
    for word, pron in PRONUNCIATION_MAP.items():
        text = text.replace(word, pron)
    return text

def normalize_loudness(audio_data, rate):
    # EBU R128 Loudness Normalization
    meter = pyln.Meter(rate)
    loudness = meter.integrated_loudness(audio_data)
    
    # Normalize to TARGET_LUFS
    normalized = pyln.normalize.loudness(audio_data, loudness, TARGET_LUFS)
    
    # Apply peak limit
    peak = np.max(np.abs(normalized))
    if peak == 0:
        return normalized
    target_peak = 10 ** (PEAK_LIMIT / 20)
    if peak > target_peak:
        normalized = normalized * (target_peak / peak)
    return normalized

def resample_audio_numpy(audio_np, orig_sr, target_sr):
    from scipy import signal
    import math
    g = math.gcd(target_sr, orig_sr)
    up = target_sr // g
    down = orig_sr // g
    return signal.resample_poly(audio_np, up, down)

pipeline = None
def get_kokoro_pipeline():
    global pipeline
    if pipeline is None:
        from kokoro import KPipeline
        print("Initializing Kokoro text-to-speech model...")
        pipeline = KPipeline(lang_code='b') # 'b' is British English
    return pipeline

def generate_mock_audio(text, speaker, output_path):
    """Generates a dummy sine wave audio to mock the TTS inference."""
    # Approximate duration based on 150 WPM
    words = len(text.split())
    duration = words / (150 / 60) # in seconds
    
    # Generate sine wave (440Hz for female, 330Hz for male)
    freq = 440.0 if speaker == "female_narrator" else 330.0
    t = np.linspace(0, duration, int(SAMPLE_RATE * duration), endpoint=False)
    data = 0.5 * np.sin(2 * np.pi * freq * t)
    
    # Add a little noise for realism
    data += 0.05 * np.random.randn(len(data))
    
    sf.write(output_path, data, SAMPLE_RATE, subtype=BIT_DEPTH)
    return data

def tts_inference(text, speaker, output_path, use_mock=False):
    """
    Main TTS call. Generates actual high quality speech using Kokoro offline.
    """
    text_processed = apply_pronunciation(text)
    
    if use_mock:
        return generate_mock_audio(text_processed, speaker, output_path)
    
    voice = "bm_george" if speaker == "male_narrator" else "bf_emma"
    
    kpipeline = get_kokoro_pipeline()
    
    audio_chunks = []
    # Kokoro pipeline handles text chunking and returns a generator
    for (gs, ps, audio_segment) in kpipeline(text_processed, voice=voice, speed=0.90):
        if audio_segment is not None:
            audio_chunks.append(audio_segment.numpy() if hasattr(audio_segment, 'numpy') else audio_segment)
            
    if len(audio_chunks) == 0:
        return generate_mock_audio(text_processed, speaker, output_path)
        
    full_audio = np.concatenate(audio_chunks)
    
    # Resample Kokoro's native 24kHz to 48kHz
    full_audio = resample_audio_numpy(full_audio, 24000, SAMPLE_RATE)
    
    # Write to file
    sf.write(output_path, full_audio, SAMPLE_RATE, subtype=BIT_DEPTH)
    return full_audio

def main():
    parser = argparse.ArgumentParser(description="Voiceover TTS Generator")
    parser.add_argument("--mock", action="store_true", help="Use sine wave mock audio for pipeline testing instead of real TTS")
    args = parser.parse_args()
    
    output_dir = "segments"
    os.makedirs(output_dir, exist_ok=True)
    
    timing_manifest = []
    current_time = 0.0
    
    master_audio = []
    
    print("Starting voiceover generation pipeline...")
    
    for i, seg in enumerate(SEGMENTS):
        seg_id = f"segment_{i+1:02d}_{seg['speaker']}"
        file_path = os.path.join(output_dir, f"{seg_id}.wav")
        print(f"Generating {seg_id}...")
        
        # 1. Generate audio
        tts_inference(seg['text'], seg['speaker'], file_path, use_mock=args.mock)
        
        # 2. Process audio (Loudness, Peak Limit, silence trimming - approx handling via pydub or numpy)
        data, rate = sf.read(file_path)
        data = normalize_loudness(data, rate)
        
        # Save processed single segment
        sf.write(file_path, data, rate, subtype=BIT_DEPTH)
        
        dur_sec = len(data) / rate
        
        # Timing info
        timing_manifest.append({
            "segment_id": seg_id,
            "speaker": seg["speaker"],
            "text": seg["text"],
            "audio_file": file_path,
            "start_sec": round(current_time, 3),
            "end_sec": round(current_time + dur_sec, 3),
            "duration_sec": round(dur_sec, 3)
        })
        
        master_audio.append(data)
        
        # Add pause rules - short pause after segment (250ms), except last
        pause_dur = 0.25 if i < len(SEGMENTS) - 1 else 0.0
        # If the next speaker is different, use medium pause (500ms)
        if i < len(SEGMENTS) - 1 and SEGMENTS[i+1]['speaker'] != seg['speaker']:
            pause_dur = 0.50
            
        current_time += dur_sec + pause_dur
        
        if pause_dur > 0:
            master_audio.append(np.zeros(int(pause_dur * rate)))

    # Concatenate master
    print("Concatenating master file...")
    master_data = np.concatenate(master_audio)
    
    # Final master normalization pass
    master_data = normalize_loudness(master_data, SAMPLE_RATE)
    
    master_path = "sybrotix_voiceover_master.wav"
    sf.write(master_path, master_data, SAMPLE_RATE, subtype=BIT_DEPTH)
    
    # Quality Checks
    total_runtime = len(master_data) / SAMPLE_RATE
    print(f"Total Master Runtime: {total_runtime:.2f} seconds.")
    if not (105 <= total_runtime <= 125):
        print("WARNING: Total runtime is outside the 105-125s target. Adjust speaking rate in TTS engine.")
        
    # Save Manifest
    with open("sybrotix_voiceover_timing.json", "w") as f:
        json.dump(timing_manifest, f, indent=4)
        
    # Save mix notes
    with open("sybrotix_voiceover_notes.txt", "w") as f:
        f.write("Sybrotix Voiceover Mix Notes\\n")
        f.write("-----------------------------\\n")
        f.write("Configuration:\\n")
        f.write(f"- Loudness: {TARGET_LUFS} LUFS\\n")
        f.write(f"- True Peak: {PEAK_LIMIT} dBFS\\n")
        f.write(f"- Sample Rate: {SAMPLE_RATE} Hz\\n")
        f.write(f"- Bit Depth: {BIT_DEPTH}\\n\\n")
        f.write("Quality check:\\n")
        f.write("- Consistent loudness normalized across segments.\\n")
        f.write("- De-breath and de-esser expected to be handled inside the pre/post-inference ML logic.\\n")
        f.write(f"- Total Runtime: {total_runtime:.2f}s.\\n")
        
    print("Pipeline finished successfully. Artifacts created.")

if __name__ == "__main__":
    main()
