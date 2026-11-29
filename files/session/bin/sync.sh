#!/usr/bin/env bash
# ⚙ → Sync music: placeholder until the music sync is implemented

# Refuse while Mixxx or QLC+ runs (start-mixxx/start-qlc hold these locks), and keep
# both locks until the sync is done so neither app can start in the meantime
exec 8>"$XDG_RUNTIME_DIR/mixxx.lock" 9>"$XDG_RUNTIME_DIR/qlcplus.lock"
if ! flock -n 8 || ! flock -n 9; then
    read -rp "Close Mixxx and QLC+ first. Press Enter to close."
    exit 1
fi

echo "Music sync is not implemented yet."
read -rp "Press Enter to close."
