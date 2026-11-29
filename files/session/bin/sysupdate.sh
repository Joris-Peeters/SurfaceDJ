#!/usr/bin/env bash
# ⚙ → Update: pull the config repo, then apply it and upgrade all packages (decman)
cd "%repo%" || exit 1
source "$HOME/bin/online.sh"

if ! go_online; then
    read -rp "No network. Press Enter to close."
    exit 1
fi

echo "Checking for config changes..."
if ! git fetch; then
    read -rp "Could not reach GitHub. Press Enter to close."
    exit 1
fi
changes=$(git log --oneline 'HEAD..@{u}')
echo "${changes:-No config changes.}"
echo
read -rp "Press Enter to update (close this window to cancel)..."

if git pull --ff-only && sudo decman; then
    read -rp "Done. Press Enter to close."
else
    read -rp "Update failed, see above. Press Enter to close."
fi
