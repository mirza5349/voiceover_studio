#!/usr/bin/env bash
# install.sh
set -e

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )"
DESKTOP_DIR="$HOME/.local/share/applications"
DESKTOP_FILE="$DESKTOP_DIR/sybrotix-voice.desktop"

echo "Making scripts executable..."
chmod +x "$SCRIPT_DIR/launch.sh"

echo "Creating Desktop App shortcut..."

mkdir -p "$DESKTOP_DIR"

# Write the .desktop file for Ubuntu/GNOME application menu
cat > "$DESKTOP_FILE" << EOL
[Desktop Entry]
Version=1.0
Name=Sybrotix Voice Studio
Comment=Offline Desktop Text to Speech Studio powered by Kokoro
Exec=$SCRIPT_DIR/launch.sh
Icon=utilities-terminal
Terminal=true
Type=Application
Categories=AudioVideo;Audio;
EOL

chmod +x "$DESKTOP_FILE"

echo "Done! You can now find 'Sybrotix Voice Studio' in your Ubuntu application menu!"
echo "(Or hit the Windows/Super key and type 'Sybrotix')"
