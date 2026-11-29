import subprocess

import decman
from decman.plugins import aur, pacman

# Key that signs wlogout releases (files/session/wlogout.asc), checked by makepkg
WLOGOUT_KEY = "F4FDB18A9937358364B276E9E25D679AF73C6D2F"


class Session(decman.Module):
    """Touch session: tty1 autologin → labwc with waybar, wlogout, foot and wvkbd."""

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
            "wlr-randr",  # output scaling
            "polkit",  # reboot/shut down as a normal user
            "ttf-dejavu",
            "otf-font-awesome",  # waybar icons
            "jack2",  # waybar needs a `jack` provider; pipewire-jack would bring PipeWire
        }

    @aur.packages
    def aur_packages(self) -> set[str]:
        return {"wlogout", "wvkbd", "wlrctl"}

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
            f"{home}/.config/waybar/config.jsonc": "waybar/config.jsonc",
            f"{home}/.config/waybar/style.css": "waybar/style.css",
            f"{home}/.config/wlogout/layout": "wlogout/layout",
            f"{home}/.config/wlogout/style.css": "wlogout/style.css",
        }
        files = {t: decman.File(source_file=f"files/session/{s}") for t, s in system.items()}
        files |= {
            t: decman.File(source_file=f"files/session/{s}", owner=self.user)
            for t, s in user.items()
        }
        return files

    def file_variables(self) -> dict[str, str]:
        return {"%user%": self.user, "%scale%": str(self.scale)}

    def before_update(self, store):
        # Import the key into the user's keyring (AUR builds run as the user)
        as_user = ["runuser", "-u", self.user, "--"]
        gnupg = f"/home/{self.user}/.gnupg"
        subprocess.run(as_user + ["mkdir", "-p", "-m", "700", gnupg], check=True)
        gpg = as_user + ["gpg", "--homedir", gnupg]
        has_key = subprocess.run(gpg + ["--list-keys", WLOGOUT_KEY], capture_output=True)
        if has_key.returncode != 0:
            decman.prg(gpg + ["--import", "files/session/wlogout.asc"])
