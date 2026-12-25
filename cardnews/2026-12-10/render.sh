#!/bin/bash
# 사용: ./render.sh draft  → cards_draft/png/*.png
V=$1; cd "$(dirname "$0")/cards_$V"; mkdir -p png
for f in [0-9]*.html; do
 "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless --disable-gpu --hide-scrollbars --allow-file-access-from-files --window-size=1080,1350 --screenshot="png/${f%.html}.png" "file://$PWD/$f" >/dev/null 2>&1
done; ls png
