#!/usr/bin/env bash
# Setup for minimal.py: pycairo + Playfair Display (via npm @fontsource) + Inter.
set -e
python3 -c "import cairo" 2>/dev/null || pip install --break-system-packages -q pycairo
python3 -c "import fontTools, brotli" 2>/dev/null || pip install --break-system-packages -q fonttools brotli
mkdir -p ~/.fonts
if ! fc-list | grep -qi "Playfair Display:style=Bold Italic"; then
  T=$(mktemp -d); (cd "$T" && npm pack @fontsource/playfair-display >/dev/null 2>&1 && tar xzf fontsource-playfair-display-*.tgz)
  python3 - "$T" <<'E'
import sys, os
from fontTools.ttLib import TTFont
d = sys.argv[1] + "/package/files/"
for w in ["700-normal", "700-italic", "400-italic"]:
    f = TTFont(d + f"playfair-display-latin-{w}.woff2"); f.flavor = None
    f.save(os.path.expanduser(f"~/.fonts/PlayfairDisplay-{w}.ttf"))
E
fi
if ! fc-list | grep -qi "Inter:style=Bold"; then
  T=$(mktemp -d); (cd "$T" && npm pack @fontsource/inter >/dev/null 2>&1 && tar xzf fontsource-inter-*.tgz)
  python3 - "$T" <<'E'
import sys, os
from fontTools.ttLib import TTFont
f = TTFont(sys.argv[1] + "/package/files/inter-latin-700-normal.woff2"); f.flavor = None
f.save(os.path.expanduser("~/.fonts/Inter-Bold.ttf"))
E
fi
fc-cache -f >/dev/null
fc-list | grep -qi "Playfair Display" && python3 -c "import cairo" && echo "setup ok"
