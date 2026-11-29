import decman
from decman.plugins import aur, pacman, systemd

# AUR packages are built in a chroot that needs several GB; /tmp is RAM
decman.aur.build_dir = "/var/tmp/decman/build"


class Base(decman.Module):
    """Hardware-independent base system, shared by every machine.

    Not a source on its own: it declares no kernel, so decman would remove it.
    Each machine has its own source file (e.g. source_surface.py) that registers Base
    plus its hardware module.
    """

    def __init__(self):
        super().__init__("base")

    @pacman.packages
    def pacman_packages(self) -> set[str]:
        return {
            # Installed by archinstall (decman removes undeclared packages)
            "base",
            "base-devel",
            "btrfs-progs",
            "efibootmgr",
            "git",
            "linux-firmware",
            "sudo",
            "zram-generator",
            # Performance
            "cpupower",
            "realtime-privileges",  # `realtime` group (user added in the source file)
            # Network: networkd does DHCP (Ethernet and Wi-Fi), iwd connects to Wi-Fi
            "iwd",
            "bluez",
            "bluez-utils",  # bluetoothctl, to pair the SMC-PAD
            # Storage: guest USB sticks (mounted by udiskie, see Session)
            "udisks2",
            "exfatprogs",
            "dosfstools",
            # Tools
            "fastfetch",
            "nano",
        }

    @aur.packages
    def aur_packages(self) -> set[str]:
        return {
            "decman",
            "hfsprogs",  # Mac-formatted USB sticks
        }

    @systemd.units
    def units(self) -> set[str]:
        return {
            "cpupower.service",
            "systemd-timesyncd.service",  # enabled by archinstall (NTP)
            "systemd-networkd.service",  # enabled by archinstall (ISO network config)
            "systemd-resolved.service",  # same; archinstall also links /etc/resolv.conf
            "iwd.service",
            "bluetooth.service",
        }

    def files(self) -> dict[str, decman.File]:
        files = {
            "/etc/systemd/system/cpupower.service.d/governor.conf": "cpupower.conf",
            "/etc/systemd/network/20-ethernet.network": "network/20-ethernet.network",
            "/etc/systemd/network/20-wlan.network": "network/20-wlan.network",
            "/etc/udev/rules.d/80-wifi-off.rules": "wifi-off.rules",
        }
        return {t: decman.File(source_file=f"files/base/{s}") for t, s in files.items()}
