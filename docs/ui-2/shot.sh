#!/bin/sh
# usage: shot.sh <name> <width> <height>  -> docs/ui-2/<name>.png (headless Chrome, own profile folder, the Lab console Models page)
D=$(dirname "$0"); OUT=$(cygpath -w "$D"); PROF=$(cygpath -w "$D/.profile")
timeout 80 "/c/Program Files/Google/Chrome/Application/chrome.exe" --headless=new --disable-gpu --hide-scrollbars --user-data-dir="$PROF" --window-size="$2,$3" --timeout=8000 --screenshot="$OUT/$1.png" "http://127.0.0.1:8765/models" >/dev/null 2>&1
