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
            # Tools
            "fastfetch",
            "nano",
        }

    @aur.packages
    def aur_packages(self) -> set[str]:
        return {"decman"}

    @systemd.units
    def units(self) -> set[str]:
        return {
            "cpupower.service",
            "systemd-timesyncd.service",  # enabled by archinstall (NTP)
        }

    def files(self) -> dict[str, decman.File]:
        return {
            "/etc/systemd/system/cpupower.service.d/governor.conf": decman.File(
                source_file="files/base/cpupower.conf"
            ),
        }
