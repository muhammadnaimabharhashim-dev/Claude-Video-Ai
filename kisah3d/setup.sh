#!/bin/bash
# One-time setup in a fresh Linux session (~5-8 min). Safe to re-run.
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
export DEBIAN_FRONTEND=noninteractive
PKGS="espeak-ng libegl-mesa0 libgl1-mesa-dri libegl1 ffmpeg"
apt-get install -y -q $PKGS >/dev/null 2>&1 || (apt-get update -q >/dev/null 2>&1 && apt-get install -y -q $PKGS >/dev/null 2>&1)
pip install --break-system-packages -q moderngl glcontext scipy pillow numpy 2>&1 | grep -v -i warning || true
python3 -c "import torch" 2>/dev/null || pip install --break-system-packages -q torch torchaudio 2>&1 | grep -v -i warning || true
python3 -c "import TTS" 2>/dev/null || pip install --break-system-packages -q coqui-tts 2>&1 | grep -v -i warning || true
python3 -c "import torchcodec" 2>/dev/null || pip install --break-system-packages -q torchcodec 2>&1 | grep -v -i warning || true
V="${KISAH3D_VOICE:-$HOME/kisah3d_voice}"; mkdir -p "$V"
for f in checkpoint_1260000-inference.pth config.json speakers.pth; do
  [ -s "$V/$f" ] || curl -sSL -o "$V/$f" "https://github.com/Wikidepia/indonesian-tts/releases/download/v1.2/$f"
done
python3 -c "import moderngl; moderngl.create_standalone_context(backend='egl'); print('GL ok')"
cd "$HERE" && python3 -c "import voice; voice.say('Ujian suara.', 'ardi', '/tmp/kisah3d_test.wav'); print('voice ok')" 2>&1 | grep -E "ok|Error|error" | tail -3
