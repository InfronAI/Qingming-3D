#!/bin/sh
set -eu
mkdir -p .tools review versions output
python3.11 -m venv .tools/venv
.tools/venv/bin/pip install -r requirements.txt
command -v ffmpeg
command -v ffprobe
if [ ! -x "${BLENDER:-.tools/Blender.app/Contents/MacOS/Blender}" ]; then
    test "$(uname -sm)" = "Darwin arm64" || { echo 'Set BLENDER to the Blender 4.5.17 executable';exit 1; }
    (
    cd .tools
    file=blender-4.5.17-macos-arm64.dmg
    test -f "$file" || curl -fsSL --retry 3 "https://download.blender.org/release/Blender4.5/$file" -o "$file"
    echo "42e93c32d8c7a2eff057139de332fbab029ba21d08163b14269e7c342163e406  $file" | shasum -a 256 -c -
    hdiutil attach -readonly -nobrowse -mountpoint "$PWD/mount" "$file"
    trap 'hdiutil detach "$PWD/mount"' EXIT
    ditto mount/Blender.app Blender.app
    )
fi
./blend --version | head -n 1
