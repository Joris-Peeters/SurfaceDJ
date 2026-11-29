import decman
from decman.plugins import aur, pacman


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
