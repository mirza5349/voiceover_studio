# Sybrotix Voice Studio

Sybrotix Voice Studio is a state-of-the-art offline Desktop Text-to-Speech Engine explicitly designed for UAV and Aviation operators. It leverages the high-fidelity Kokoro-82M neural model to deliver highly professional, emotionally balanced voiceovers entirely offline.

## Single-File Installation (Recommended)

The easiest way to share and install this tool on any Ubuntu 22.04 system is to use the provided monolithic installer.

**Steps:**
1. Download or share the `setup_sybrotix_voice_studio.sh` script.
2. Open a terminal and run the following command to make it executable:
   ```bash
   chmod +x setup_sybrotix_voice_studio.sh
   ```
3. Run the installer:
   ```bash
   bash setup_sybrotix_voice_studio.sh
   ```

**What it does:**
The script automatically builds a hidden Python environment at `~/.sybrotix-voice-studio`, extracts the UI code natively, installs all machine learning prerequisites offline, and pins a seamless **Desktop Shortcut** straight to your Ubuntu Application Menu.

## How to use the Software
Once installed via the script:
- Press the `Windows/Super` key to open your application search.
- Type **Sybrotix** and click on the "Sybrotix Voice Studio" icon.
- Your local standard browser will open presenting the Studio Interface!

### Dynamic Pacing
You can dynamically alter pacing mid-sentence in the text box using tags. For example:
`Welcome to operations. [speed=0.6] Danger detected.`

## Manual Setup
If you wish to test or run the isolated modules manually:
`pip install -r requirements.txt`
`python3 app.py`

Enjoy rendering premium, professional voiceovers completely independently of cloud infrastructure!
