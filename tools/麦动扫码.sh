#!/bin/bash
set -eu
dir="$(cd "$(dirname "$0")" && pwd)"
if [[ -f "$dir/deck_lan.py" ]]; then
    bridge="$dir/deck_lan.py"
else
    bridge="$dir/MaidongDeck/tools/deck_lan.py"
fi
if [[ ! -t 0 ]]; then
    exec konsole --hold -e python3 "$bridge"
fi
exec python3 "$bridge"
