import os
import subprocess

import decman
from decman.plugins import pacman

# linux-surface package signing key (files/surface/surface.asc)
SURFACE_KEY = "56C464BAAC421453"


class Surface(decman.Module):
    """Surface Pro 5: linux-surface kernel, touch, UKI and kernel cmdline."""

    def __init__(self):
        super().__init__("surface")

    @pacman.packages
    def pacman_packages(self) -> set[str]:
        # The stock `linux` from archinstall is not declared, so decman removes it.
        # mkinitcpio is declared so removing `linux` doesn't take it along.
        return {
            "linux-surface",
            "mkinitcpio",
            "iptsd",  # touch; started by its udev rule, nothing to enable
            "intel-ucode",
            "linux-firmware-marvell",  # Wi-Fi/Bluetooth chip
        }

    def files(self) -> dict[str, decman.File]:
        return {
            "/etc/pacman.conf": decman.File(source_file="files/surface/pacman.conf"),
            "/etc/mkinitcpio.d/linux-surface.preset": decman.File(
                source_file="files/surface/linux-surface.preset"
            ),
            "/etc/kernel/cmdline": decman.File(source_file="files/surface/cmdline"),
            "/etc/vconsole.conf": decman.File(source_file="files/surface/vconsole.conf"),
        }

    def file_variables(self) -> dict[str, str]:
        root_uuid = subprocess.run(
            ["findmnt", "-no", "UUID", "/"], capture_output=True, text=True, check=True
        ).stdout.strip()
        return {"%root_uuid%": root_uuid}

    def before_update(self, store):
        os.makedirs("/boot/EFI/BOOT", exist_ok=True)
        has_key = subprocess.run(
            ["pacman-key", "--list-keys", SURFACE_KEY], capture_output=True
        )
        if has_key.returncode != 0:
            decman.prg(["pacman-key", "--add", "files/surface/surface.asc"])
            decman.prg(["pacman-key", "--lsign-key", SURFACE_KEY])

    def on_change(self, store):
        # Rebuild the UKI after cmdline/preset/vconsole changes. Kernel and microcode
        # updates are handled by mkinitcpio's own pacman hook.
        if os.path.exists("/boot/vmlinuz-linux-surface"):
            decman.prg(["mkinitcpio", "-p", "linux-surface"])
