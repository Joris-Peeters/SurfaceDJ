#!/usr/bin/env bash
# First-time setup after archinstall: install decman from the AUR and apply this repo.
# Run as your normal user from the repo: ./bootstrap.sh [source]  (default: source_surface.py)
set -euo pipefail
cd "$(dirname "$(realpath "$0")")"
source_file="$PWD/${1:-source_surface.py}"

if [[ $EUID -eq 0 ]]; then
    echo "Run as your normal user, not root." >&2
    exit 1
fi

if ! pacman -Q decman &>/dev/null; then
    tmp=$(mktemp -d)
    git clone https://aur.archlinux.org/decman.git "$tmp"
    (cd "$tmp" && makepkg -sirc)
    rm -rf "$tmp"
fi

# Pass 1: files and hooks only (pacman.conf with extra repos, signing keys).
# Then sync the new repos' databases.
sudo decman --source "$source_file" --only files
sudo pacman -Syu

# Pass 2: everything (e.g. swaps the kernel and builds the UKI).
# If this fails, don't reboot: fix the problem and run `sudo decman` again.
sudo decman
