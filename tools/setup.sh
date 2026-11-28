#!/usr/bin/env bash
# One-time setup for a fresh session: python libs + fonts. Run from anywhere.
set -e
cd "$(dirname "$0")/.."
python3 -c "import cairo, numpy, PIL" 2>/dev/null || pip install --break-system-packages -q pycairo numpy pillow
mkdir -p ~/.fonts && cp fonts/*.ttf ~/.fonts/ && fc-cache -f >/dev/null
command -v ffmpeg >/dev/null || { echo "ffmpeg missing: install it (apt-get install -y ffmpeg)"; exit 1; }
echo "setup ok"
