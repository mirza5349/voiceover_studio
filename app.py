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
with gr.Blocks(title="Sybrotix Voiceover Studio", theme=gr.themes.Soft()) as demo:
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
