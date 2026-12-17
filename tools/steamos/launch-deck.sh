#!/bin/bash
set -u
cd "$HOME/Android_Waydroid" || exit 1
log="$HOME/.cache/maidong-start.log"
exec >"$log" 2>&1
echo "start $(date -Is)"
wlr-randr --output X11-1 --custom-mode "$RESOLUTION" || true
waydroid session start &
session=$!
deadline=$((SECONDS+75))
while (( SECONDS < deadline )); do
    if [[ $(timeout 4 waydroid prop get sys.boot_completed 2>/dev/null) == 1 ]] &&
       timeout 5 waydroid app list 2>/dev/null | grep -Fx "packageName: com.local.ktv.deck" >/dev/null; then
        echo "ready $(date -Is)"
        waydroid prop set persist.waydroid.fake_wifi "$(cat config/fake_wifi)"
        waydroid prop set persist.waydroid.fake_touch "$(cat config/fake_touch)"
        sudo -n /usr/bin/waydroid-startup-scripts
        waydroid show-full-ui
        if waydroid app launch com.local.ktv.deck; then
            env -u LD_PRELOAD -u LD_LIBRARY_PATH DISPLAY="$DECK_HOST_DISPLAY" /usr/bin/python3 "$HOME/Android_Waydroid/maidong-pad.py" "$$" >"$HOME/.cache/maidong-pad.log" 2>&1 &
            pad=$!
            trap 'kill "$pad" 2>/dev/null || true' EXIT
            echo "launched $(date -Is)"
            wait "$session"
            exit $?
        fi
    fi
    sleep 0.6
done
echo "Android/app readiness timed out"
waydroid show-full-ui
wait "$session"
