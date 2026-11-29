"""Run decman without questions: pacman without confirmation, no PKGBUILD review.

- pacman: `--noconfirm` through decman's documented command overrides. If pacman
  hits something it can't decide safely (e.g. a conflict), it stops with an error.
- AUR: decman 1.2.2 has no option to skip its own questions, so its yes/no prompt
  is patched: "Review PKGBUILD or show diff?" → no, everything else ("Build this
  package?", "Proceed?") → its default (yes). If a decman update changes the
  prompt, the questions simply come back.
"""

import decman
import decman.core.output as output
from decman.plugins.aur.commands import AurCommands  # subclass of PacmanCommands


class NoConfirm(AurCommands):
    """Every pacman command decman runs that would ask for confirmation."""

    def install(self, pkgs):
        return super().install(pkgs) + ["--noconfirm"]

    def upgrade(self):
        return super().upgrade() + ["--noconfirm"]

    def remove(self, pkgs):
        return super().remove(pkgs) + ["--noconfirm"]

    def install_as_dependencies(self, pkgs):  # AUR build dependencies
        return super().install_as_dependencies(pkgs) + ["--noconfirm"]

    def install_files_as_dependencies(self, pkg_files):  # built AUR packages
        return super().install_files_as_dependencies(pkg_files) + ["--noconfirm"]


def _answer(msg, default=None):
    if msg.startswith("Review PKGBUILD"):
        return False
    return True if default is None else default


def apply():
    decman.pacman.commands = NoConfirm()
    decman.aur.commands = NoConfirm()
    output.prompt_confirm = _answer
