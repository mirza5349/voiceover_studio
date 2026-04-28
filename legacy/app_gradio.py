import os
import re
import uuid
from datetime import datetime
from pathlib import Path

os.environ.setdefault("HF_HUB_DISABLE_XET", "1")
os.environ.setdefault("HF_HUB_ENABLE_HF_TRANSFER", "0")
os.environ.setdefault("CUDA_VISIBLE_DEVICES", "")

import gradio as gr
import numpy as np
import soundfile as sf


SAMPLE_RATE = 48000
BIT_DEPTH = "PCM_24"
APP_DIR = Path.home() / ".sybrotix-voice-studio"
OUTPUT_DIR = APP_DIR / "outputs"
VOICE_CHOICES = [
    "bf_emma",
    "bm_george",
    "bf_alice",
    "bm_fable",
    "bm_lewis",
]
VOICE_LABELS = {
    "bf_emma": "Emma (Female)",
    "bm_george": "George (Male)",
    "bf_alice": "Alice (Female)",
    "bm_fable": "Fable (Male)",
    "bm_lewis": "Lewis (Male)",
}

STUDIO_CSS = """
:root {
    --bg: #080d16;
    --surface: #111827;
    --surface-2: #151f31;
    --surface-3: #1b2740;
    --border: rgba(148, 163, 184, 0.18);
    --text: #f8fafc;
    --muted: #a7b0c0;
    --accent: #745cff;
    --accent-2: #16c7b7;
    --danger: #f87171;
}

body,
.gradio-container {
    background:
        radial-gradient(circle at 78% 10%, rgba(116, 92, 255, 0.16), transparent 30%),
        linear-gradient(145deg, #080d16 0%, #101827 52%, #080d16 100%) !important;
    color: var(--text) !important;
    font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif !important;
}

.gradio-container {
    min-height: 100vh;
}

.contain,
.gradio-container > .main {
    max-width: none !important;
}

footer {
    display: none !important;
}

.app-shell {
    max-width: 1500px;
    margin: 0 auto;
    padding: 0 18px 24px;
}

.sidebar {
    min-height: 860px;
    padding: 20px 18px;
    border-right: 1px solid var(--border);
    background: linear-gradient(180deg, rgba(16, 24, 39, 0.98), rgba(10, 15, 26, 0.98));
}

.brand {
    display: flex;
    gap: 12px;
    align-items: center;
    margin-bottom: 28px;
}

.brand-mark,
.avatar,
.voice-avatar {
    display: grid;
    place-items: center;
    color: #ffffff;
    background: linear-gradient(135deg, #5b6cff, #8b5cf6);
    box-shadow: 0 18px 36px rgba(116, 92, 255, 0.28);
}

.brand-mark {
    width: 42px;
    height: 42px;
    border-radius: 12px;
    font-weight: 900;
}

.brand-title {
    font-size: 16px;
    font-weight: 850;
}

.brand-subtitle,
.muted,
.developer-role {
    color: var(--muted);
}

.brand-subtitle,
.developer-role {
    font-size: 12px;
}

.new-project {
    display: flex;
    align-items: center;
    justify-content: center;
    min-height: 54px;
    margin-bottom: 22px;
    border-radius: 8px;
    background: linear-gradient(135deg, #5b6cff, #8b5cf6);
    font-weight: 850;
}

.nav-item {
    padding: 14px 14px;
    margin: 8px 0;
    border-radius: 8px;
    color: #d7deec;
    font-weight: 700;
}

.nav-item.active {
    background: rgba(116, 92, 255, 0.16);
    color: #ffffff;
}

.sidebar-spacer {
    min-height: 315px;
}

.storage-label {
    color: var(--muted);
    font-size: 13px;
}

.storage-value {
    margin-top: 4px;
    font-size: 13px;
}

.storage-track {
    height: 8px;
    margin-top: 10px;
    border-radius: 999px;
    background: rgba(148, 163, 184, 0.18);
    overflow: hidden;
}

.storage-fill {
    width: 58%;
    height: 100%;
    background: linear-gradient(90deg, #745cff, #16c7b7);
}

.developer {
    display: flex;
    gap: 12px;
    align-items: center;
    margin-top: 26px;
    padding-top: 18px;
    border-top: 1px solid var(--border);
}

.avatar {
    width: 44px;
    height: 44px;
    border-radius: 50%;
    font-weight: 900;
}

.developer-name {
    font-weight: 850;
}

.topbar {
    min-height: 68px;
    border-bottom: 1px solid var(--border);
}

.hero h1 {
    margin: 0;
    font-size: 30px;
    letter-spacing: 0;
}

.hero p {
    margin: 8px 0 0;
    color: var(--muted);
}

.tabs {
    display: flex;
    gap: 30px;
    margin: 24px 0 20px;
    border-bottom: 1px solid var(--border);
}

.tab {
    padding: 0 0 14px;
    color: var(--muted);
    font-weight: 850;
}

.tab.active {
    color: #ffffff;
    border-bottom: 3px solid var(--accent);
}

.studio-card,
.settings-card,
.library-card,
.player-card {
    border: 1px solid var(--border);
    border-radius: 8px;
    background: linear-gradient(180deg, rgba(21, 31, 49, 0.94), rgba(12, 18, 31, 0.94));
    box-shadow: 0 22px 60px rgba(0, 0, 0, 0.26);
}

.studio-card,
.settings-card,
.library-card,
.player-card {
    padding: 20px;
}

.settings-title {
    margin: 0 0 18px;
    font-size: 20px;
    font-weight: 850;
}

.voice-preview {
    display: flex;
    gap: 14px;
    align-items: center;
    min-height: 76px;
    margin: 14px 0;
    padding: 14px;
    border: 1px solid var(--border);
    border-radius: 8px;
    background: rgba(148, 163, 184, 0.08);
}

.voice-avatar {
    width: 54px;
    height: 54px;
    border-radius: 50%;
    font-weight: 900;
}

.notice {
    padding: 14px;
    border-radius: 8px;
    background: rgba(37, 99, 235, 0.16);
    color: #c7d2fe;
    line-height: 1.45;
}

.counter {
    color: var(--muted);
    font-size: 13px;
}

.status-ok {
    color: #8ee6d8;
}

.status-error {
    color: var(--danger);
}

.empty-library {
    padding: 22px;
    border: 1px dashed rgba(148, 163, 184, 0.28);
    border-radius: 8px;
    color: var(--muted);
    text-align: center;
}

.library-title {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    margin-bottom: 12px;
}

.library-title h2 {
    margin: 0;
    font-size: 20px;
}

.badge {
    display: inline-flex;
    align-items: center;
    min-height: 32px;
    padding: 0 12px;
    border-radius: 999px;
    background: rgba(116, 92, 255, 0.16);
    color: #c4b5fd;
    font-weight: 850;
}

.gradio-container .block,
.gradio-container .form,
.gradio-container .panel,
.gradio-container .input-container,
.gradio-container .wrap,
.gradio-container .table-wrap,
.gradio-container .dataframe,
.gradio-container .generating {
    background: transparent !important;
    border-color: var(--border) !important;
    color: var(--text) !important;
}

.gradio-container textarea,
.gradio-container input,
.gradio-container select {
    background: rgba(15, 23, 42, 0.86) !important;
    color: var(--text) !important;
    border-color: var(--border) !important;
    box-shadow: none !important;
}

.gradio-container textarea::placeholder {
    color: #9aa5b8 !important;
}

.gradio-container label,
.gradio-container .label-wrap,
.gradio-container .block-title,
.gradio-container .wrap > span {
    color: #e5edf8 !important;
    font-weight: 750 !important;
}

.gradio-container button.primary,
.gradio-container .gr-button-primary {
    min-height: 48px !important;
    border: 0 !important;
    background: linear-gradient(135deg, #5b6cff, #8b5cf6) !important;
    color: #ffffff !important;
    font-weight: 850 !important;
}

.gradio-container button.secondary,
.gradio-container .gr-button-secondary {
    min-height: 48px !important;
    border: 1px solid var(--border) !important;
    background: rgba(148, 163, 184, 0.1) !important;
    color: #e2e8f0 !important;
    font-weight: 800 !important;
}

.gradio-container table,
.gradio-container thead,
.gradio-container tbody,
.gradio-container tr,
.gradio-container td,
.gradio-container th {
    background: rgba(15, 23, 42, 0.5) !important;
    color: var(--text) !important;
    border-color: var(--border) !important;
}

.gradio-container .audio-container,
.gradio-container audio {
    background: rgba(15, 23, 42, 0.78) !important;
    color: var(--text) !important;
}

@media (max-width: 1050px) {
    .sidebar {
        min-height: auto;
        border-right: 0;
        border-bottom: 1px solid var(--border);
    }

    .sidebar-spacer {
        min-height: 24px;
    }

    .app-shell {
        padding: 0 10px 20px;
    }
}
"""


def ensure_output_dir():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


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
        pipeline = KPipeline(lang_code="b")
    return pipeline


def make_title(text):
    words = re.findall(r"[A-Za-z0-9]+", text.strip())
    if not words:
        return "Voiceover"
    title = " ".join(words[:5])
    return title[:42]


def make_output_path(title):
    ensure_output_dir()
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-") or "voiceover"
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    return OUTPUT_DIR / f"{stamp}-{slug}-{uuid.uuid4().hex[:6]}.wav"


def format_duration(path):
    try:
        info = sf.info(str(path))
        seconds = info.frames / float(info.samplerate)
    except Exception:
        return "--:--"
    minutes = int(seconds // 60)
    remainder = int(round(seconds % 60))
    return f"{minutes}:{remainder:02d}"


def synthesize_audio(text, voice, speed, output_path):
    kpipeline = get_kokoro_pipeline()
    audio_chunks = []
    segments = re.split(r"(\[speed=[0-9.]+\])", text)
    current_speed = speed

    for segment in segments:
        segment = segment.strip()
        if not segment:
            continue

        if segment.startswith("[speed=") and segment.endswith("]"):
            try:
                current_speed = float(segment[7:-1])
            except ValueError:
                pass
            continue

        print(f"Generating TTS for {voice} at speed {current_speed}")
        for (_, _, audio_segment) in kpipeline(segment, voice=voice, speed=current_speed):
            if audio_segment is not None:
                audio_chunks.append(audio_segment.numpy() if hasattr(audio_segment, "numpy") else audio_segment)

    if not audio_chunks:
        raise RuntimeError("The TTS engine did not return audio for this script.")

    full_audio = np.concatenate(audio_chunks)
    full_audio = resample_audio_numpy(full_audio, 24000, SAMPLE_RATE)
    sf.write(str(output_path), full_audio, SAMPLE_RATE, subtype=BIT_DEPTH)
    return str(output_path)


def library_rows(items):
    return [
        [
            item["title"],
            item["voice"],
            item["duration"],
            item["format"],
            item["created"],
            item["path"],
        ]
        for item in items
    ]


def library_header_html(count):
    label = "audio" if count == 1 else "audios"
    return f"""
    <div class="library-title">
        <h2>Generated Audios <span style="color:#8b5cf6;">({count})</span></h2>
        <span class="badge">Saved locally</span>
    </div>
    """ + (
        ""
        if count
        else '<div class="empty-library">Generated voiceovers will appear here after you create them.</div>'
    )


def sidebar_html():
    return """
    <aside class="sidebar">
        <div class="brand">
            <div class="brand-mark">VS</div>
            <div>
                <div class="brand-title">Voiceover Studio</div>
                <div class="brand-subtitle">Offline Kokoro TTS</div>
            </div>
        </div>
        <div class="new-project">New Project</div>
        <div class="nav-item active">Dashboard</div>
        <div class="nav-item">Generated Audio</div>
        <div class="nav-item">Voice Settings</div>
        <div class="sidebar-spacer"></div>
        <div>
            <div class="storage-label">Storage Used</div>
            <div class="storage-value">Local output library</div>
            <div class="storage-track"><div class="storage-fill"></div></div>
        </div>
        <div class="developer">
            <div class="avatar">M</div>
            <div>
                <div class="developer-name">Mirza</div>
                <div class="developer-role">Developer</div>
            </div>
        </div>
    </aside>
    """


def count_chars(text):
    text = text or ""
    return f"<div class='counter'>{len(text)} / 5000 characters</div>"


def clear_script():
    return "", count_chars(""), "<span class='muted'>Ready for a new script.</span>"


def generate_voiceover(text, voice, speed, items):
    items = items or []
    text = (text or "").strip()

    if not text:
        return (
            items,
            library_header_html(len(items)),
            library_rows(items),
            None,
            None,
            "<span class='status-error'>Please enter a dialogue script before generating audio.</span>",
        )

    title = make_title(text)
    output_path = make_output_path(title)

    try:
        generated_path = synthesize_audio(text, voice, speed, output_path)
    except Exception as exc:
        return (
            items,
            library_header_html(len(items)),
            library_rows(items),
            None,
            None,
            f"<span class='status-error'>Generation failed: {exc}</span>",
        )

    duration = format_duration(generated_path)
    item = {
        "title": title,
        "voice": VOICE_LABELS.get(voice, voice),
        "duration": duration,
        "format": "WAV 48kHz / 24-bit",
        "created": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "path": generated_path,
    }
    items = [item] + items
    status = (
        f"<span class='status-ok'>Generated and saved: "
        f"{os.path.basename(generated_path)}</span>"
    )
    return (
        items,
        library_header_html(len(items)),
        library_rows(items),
        generated_path,
        generated_path,
        status,
    )


def build_app():
    with gr.Blocks(title="Voiceover Studio") as demo:
        library_state = gr.State([])

        with gr.Row(elem_classes="app-shell"):
            with gr.Column(scale=1, min_width=235):
                gr.HTML(sidebar_html())

            with gr.Column(scale=5):
                gr.HTML(
                    """
                    <div class="topbar"></div>
                    <section class="hero" style="padding:26px 8px 0;">
                        <h1>Text to Speech</h1>
                        <p>Convert your text into natural sounding speech with a clean offline workflow.</p>
                    </section>
                    <div class="tabs">
                        <div class="tab active">Single Audio</div>
                    </div>
                    """
                )

                with gr.Row():
                    with gr.Column(scale=3):
                        with gr.Group(elem_classes="studio-card"):
                            script_input = gr.Textbox(
                                label="Dialogue Script",
                                lines=10,
                                max_lines=16,
                                placeholder="Enter your text here or paste from anywhere...",
                                elem_id="script-input",
                            )
                            char_counter = gr.HTML(count_chars(""))
                            with gr.Row():
                                clear_button = gr.Button("Clear", variant="secondary")
                                generate_button = gr.Button("Generate Audio", variant="primary")
                            status_output = gr.HTML("<span class='muted'>Ready to generate.</span>")

                        with gr.Group(elem_classes="library-card"):
                            library_header = gr.HTML(library_header_html(0))
                            generated_table = gr.Dataframe(
                                headers=["Title", "Voice", "Duration", "Format", "Created", "File"],
                                datatype=["str", "str", "str", "str", "str", "str"],
                                row_count=(0, "dynamic"),
                                column_count=(6, "fixed"),
                                value=[],
                                interactive=False,
                                wrap=True,
                                label="",
                            )

                    with gr.Column(scale=1, min_width=310):
                        with gr.Group(elem_classes="settings-card"):
                            gr.HTML("<h2 class='settings-title'>Voice Settings</h2>")
                            voice_dropdown = gr.Dropdown(
                                choices=[(VOICE_LABELS[voice], voice) for voice in VOICE_CHOICES],
                                value="bm_george",
                                label="Voice",
                            )
                            gr.HTML(
                                """
                                <div class="voice-preview">
                                    <div class="voice-avatar">AI</div>
                                    <div>
                                        <strong>Preview Voice</strong>
                                        <div class="muted">Kokoro neural narrator</div>
                                    </div>
                                </div>
                                """
                            )
                            speed_slider = gr.Slider(
                                minimum=0.5,
                                maximum=1.5,
                                value=0.90,
                                step=0.01,
                                label="Speed",
                            )
                            gr.HTML(
                                """
                                <div class="notice">
                                    Audio is generated locally as 48kHz, 24-bit WAV.
                                    Inline pacing tags like <strong>[speed=1.2]</strong> are supported.
                                </div>
                                """
                            )

                with gr.Group(elem_classes="player-card"):
                    gr.HTML(
                        "<div style='font-weight:850;margin-bottom:12px;'>Rendered Audio Preview "
                        "<span class='muted'>- Developer: Mirza</span></div>"
                    )
                    latest_audio = gr.Audio(label="Latest Output", format="wav")
                    latest_download = gr.File(label="Download Latest WAV", interactive=False)

        script_input.change(count_chars, inputs=script_input, outputs=char_counter)
        clear_button.click(clear_script, outputs=[script_input, char_counter, status_output])
        generate_button.click(
            generate_voiceover,
            inputs=[script_input, voice_dropdown, speed_slider, library_state],
            outputs=[
                library_state,
                library_header,
                generated_table,
                latest_audio,
                latest_download,
                status_output,
            ],
        )

    return demo


demo = build_app()


if __name__ == "__main__":
    ensure_output_dir()
    demo.launch(
        server_name="127.0.0.1",
        server_port=7860,
        share=False,
        inbrowser=True,
        css=STUDIO_CSS,
        theme=gr.themes.Base(),
    )
