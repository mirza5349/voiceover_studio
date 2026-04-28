#!/usr/bin/env bash
# setup_sybrotix_voice_studio.sh
# Single-File Installer for Sybrotix Voice Studio on Ubuntu 22.04

set -e

echo "================================================"
echo "  Sybrotix Voice Studio Environment Installer   "
echo "================================================"

INSTALL_DIR="$HOME/.sybrotix-voice-studio"
DESKTOP_DIR="$HOME/.local/share/applications"
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )"

echo "Checking system dependencies bounds..."
# Ensure Python3 and venv modules are present
if ! dpkg -s python3-venv >/dev/null 2>&1; then
    echo "Installing missing python3-venv..."
    sudo apt-get update
    sudo apt-get install -y python3-venv python3-pip
fi

echo "Creating installation directory at $INSTALL_DIR..."
mkdir -p "$INSTALL_DIR"
cd "$INSTALL_DIR"

if [ ! -d "venv" ]; then
    echo "Setting up secure Python virtual environment..."
    python3 -m venv venv
fi

echo "Activating virtual environment..."
source venv/bin/activate

echo "Ensuring pip is up to date..."
pip install --upgrade pip

echo "Installing TTS engine, machine learning, and interface dependencies (this may take a moment)..."
pip install torch torchaudio soundfile scipy gradio typing-extensions
pip install kokoro misaki

echo "Writing application source files..."

# Write app.py
cat > app.py << 'EOF_PYTHON'
import os
import gradio as gr
import numpy as np
import soundfile as sf
import gc

# Kokoro inference and audio requirements
SAMPLE_RATE = 48000
BIT_DEPTH = "PCM_24"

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

def synthesize_audio(text, voice, speed):
    if not text.strip():
        return None
        
    kpipeline = get_kokoro_pipeline()
    audio_chunks = []
    
    import re
    # Split the text based on tags like [speed=1.2]
    segments = re.split(r'(\[speed=[0-9.]+\])', text)
    current_speed = speed
    
    for segment in segments:
        segment = segment.strip()
        if not segment:
            continue
            
        if segment.startswith('[speed=') and segment.endswith(']'):
            try:
                current_speed = float(segment[7:-1])
            except ValueError:
                pass
            continue
            
        print(f"Generating TTS for: {voice} at speed {current_speed}")
        for (gs, ps, audio_segment) in kpipeline(segment, voice=voice, speed=current_speed):
            if audio_segment is not None:
                audio_chunks.append(audio_segment.numpy() if hasattr(audio_segment, 'numpy') else audio_segment)
            
    if len(audio_chunks) == 0:
        return None
        
    full_audio = np.concatenate(audio_chunks)
    
    # Resample Kokoro's native 24kHz to 48kHz
    full_audio = resample_audio_numpy(full_audio, 24000, SAMPLE_RATE)
    
    # Save a temporary file
    output_path = "/tmp/gradio_tts_output.wav"
    sf.write(output_path, full_audio, SAMPLE_RATE, subtype=BIT_DEPTH)
    
    return output_path

# Gradio Interface
with gr.Blocks(title="Sybrotix Voice Studio", theme=gr.themes.Soft()) as demo:
    gr.Markdown("# 🎙️ Sybrotix Corporate Voiceover Studio")
    gr.Markdown("Generate high-fidelity, professional British narrator voiceovers using the Kokoro-82M model. Audio is generated at **48kHz, 24-bit PCM**.")
    gr.Markdown("**Pro Tip:** You can dynamically change the rhythm mid-sentence by typing tags like `[speed=1.2]` before words!")
    
    with gr.Row():
        with gr.Column(scale=2):
            text_input = gr.Textbox(
                label="Dialogue Script",
                lines=8,
                placeholder="Example: Welcome to the Sybrotix Command Center. \\n[speed=0.7] Warning. \\n[speed=1.1] Anomaly detected."
            )
            
            with gr.Row():
                voice_dropdown = gr.Dropdown(
                    choices=["bf_emma", "bm_george", "bf_alice", "bm_fable", "bm_lewis"],
                    value="bm_george",
                    label="Narrator Voice"
                )
                speed_slider = gr.Slider(
                    minimum=0.5,
                    maximum=1.5,
                    value=0.90,
                    step=0.01,
                    label="Speech Rhythm / Pace"
                )
                
            generate_button = gr.Button("Simulate Offline TTS", variant="primary")
            
        with gr.Column(scale=1):
            audio_output = gr.Audio(label="Rendered Audio Preview", format="wav")

    # Connect components
    generate_button.click(
        fn=synthesize_audio,
        inputs=[text_input, voice_dropdown, speed_slider],
        outputs=[audio_output]
    )

if __name__ == "__main__":
    demo.launch(server_name="127.0.0.1", server_port=7860, share=False, inbrowser=True)
EOF_PYTHON

if [ -f "$SCRIPT_DIR/app.py" ]; then
    echo "Using upgraded application UI from repository source..."
    cp "$SCRIPT_DIR/app.py" app.py
fi

# Write launch.sh
cat > launch.sh << 'EOF_BASH'
#!/usr/bin/env bash
cd "$HOME/.sybrotix-voice-studio"
source venv/bin/activate
echo "Booting up the Sybrotix Voice Studio..."
python3 app.py
EOF_BASH
chmod +x launch.sh

echo "Creating Desktop App shortcut..."
mkdir -p "$DESKTOP_DIR"

cat > "$DESKTOP_DIR/sybrotix-voice.desktop" << EOL
[Desktop Entry]
Version=1.0
Name=Sybrotix Voice Studio
Comment=Offline Desktop Text to Speech Studio powered by Kokoro
Exec=$INSTALL_DIR/launch.sh
Icon=utilities-terminal
Terminal=true
Type=Application
Categories=AudioVideo;Audio;
EOL

chmod +x "$DESKTOP_DIR/sybrotix-voice.desktop"

echo "================================================"
echo " INSTALLATION COMPLETE! "
echo "================================================"
echo "You can now hit your Windows/Super key and search for 'Sybrotix' to open the app!"
echo "Or run: $INSTALL_DIR/launch.sh"
