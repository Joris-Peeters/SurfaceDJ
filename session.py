import os
import subprocess

import decman
from decman.plugins import aur, pacman

# Key that signs wlogout releases (files/session/wlogout.asc), checked by makepkg
WLOGOUT_KEY = "F4FDB18A9937358364B276E9E25D679AF73C6D2F"


WLOGOUT_ICONS = ["files", "sync", "update", "terminal", "reboot", "shutdown"]


class Session(decman.Module):
    """Touch session: tty1 autologin → labwc with waybar, the apps it starts (Mixxx,
    QLC+), the ⚙ menu (wlogout) and what it opens (thunar, foot, ~/bin scripts), and wvkbd."""

    def __init__(self, user: str, scale: float):
        super().__init__("session")
        self.user = user
        self.scale = scale

    @pacman.packages
    def pacman_packages(self) -> set[str]:
        return {
            "labwc",
            "waybar",
            "foot",
            "thunar",
            "mousepad",  # text editor for Thunar
            "wlr-randr",  # output scaling
            "polkit",  # reboot/shut down as a normal user
            "ttf-dejavu",
            "otf-font-awesome",  # waybar icons
            "udiskie",  # automounts USB sticks (started from labwc/autostart)
            "mixxx",
            "qt6-wayland",  # Mixxx and QLC+ run natively on Wayland (no Xwayland installed)
            "jack2",  # waybar needs a `jack` provider; pipewire-jack would bring PipeWire
        }

    @aur.packages
    def aur_packages(self) -> set[str]:
        return {
            "wlogout",
            "wvkbd",
            "wlrctl",
            "qlcplus4-bin",  # QLC+ 4 (official .deb); AUR `qlcplus` is QLC+ 5
        }

    def files(self) -> dict[str, decman.File]:
        home = f"/home/{self.user}"
        system = {
            "/etc/systemd/system/getty@tty1.service.d/autologin.conf": "autologin.conf",
            "/etc/systemd/logind.conf.d/session.conf": "logind.conf",
        }
        user = {
            f"{home}/.bash_profile": "bash_profile",
            f"{home}/.config/labwc/rc.xml": "labwc/rc.xml",
            f"{home}/.config/labwc/autostart": "labwc/autostart",
            f"{home}/.config/foot/foot.ini": "foot/foot.ini",
            f"{home}/.config/waybar/config.jsonc": "waybar/config.jsonc",
            f"{home}/.config/waybar/style.css": "waybar/style.css",
            # wlogout fills its grid column by column (no option for rows), so the
            # layout lists the buttons per column: with -b 3, row 1 is entries 1, 3, 5
            f"{home}/.config/wlogout/layout": "wlogout/layout",
            f"{home}/.config/wlogout/style.css": "wlogout/style.css",
            f"{home}/.config/wlogout/picker.css": "wlogout/picker.css",  # start-qlc
        }
        user |= {
            f"{home}/.config/wlogout/icons/{i}.svg": f"wlogout/icons/{i}.svg"
            for i in WLOGOUT_ICONS
        }
        scripts = {
            f"{home}/bin/sysupdate.sh": "bin/sysupdate.sh",
            f"{home}/bin/sync.sh": "bin/sync.sh",
            f"{home}/bin/online.sh": "bin/online.sh",
            f"{home}/bin/start-mixxx": "bin/start-mixxx",
            f"{home}/bin/start-qlc": "bin/start-qlc",
            f"{home}/bin/focus-or-start": "bin/focus-or-start",
        }
        files = {t: decman.File(source_file=f"files/session/{s}") for t, s in system.items()}
        # sudo ignores sudoers.d files without these permissions
        files["/etc/sudoers.d/10-decman"] = decman.File(
            source_file="files/session/sudoers-decman", permissions=0o440
        )
        files |= {
            t: decman.File(source_file=f"files/session/{s}", owner=self.user)
            for t, s in user.items()
        }
        files |= {
            t: decman.File(source_file=f"files/session/{s}", owner=self.user, permissions=0o755)
            for t, s in scripts.items()
        }
        return files

    def symlinks(self) -> dict[str, str]:
        # qlcplus4-bin moves the .deb's plugins to /usr/lib, but QLC+ has Debian's path
        # built in: without this link the Inputs/Outputs tab is empty
        plugins = "qt6/plugins/qlcplus"
        return {f"/usr/lib/x86_64-linux-gnu/{plugins}": f"/usr/lib/{plugins}"}

    def file_variables(self) -> dict[str, str]:
        return {
            "%user%": self.user,
            "%scale%": str(self.scale),
            "%repo%": os.getcwd(),  # decman runs from the repo (the source's folder)
        }

    def before_update(self, store):
        # Import the key into the user's keyring (AUR builds run as the user)
        as_user = ["runuser", "-u", self.user, "--"]
        gnupg = f"/home/{self.user}/.gnupg"
        subprocess.run(as_user + ["mkdir", "-p", "-m", "700", gnupg], check=True)
        gpg = as_user + ["gpg", "--homedir", gnupg]
        has_key = subprocess.run(gpg + ["--list-keys", WLOGOUT_KEY], capture_output=True)
        if has_key.returncode != 0:
            decman.prg(gpg + ["--import", "files/session/wlogout.asc"])
