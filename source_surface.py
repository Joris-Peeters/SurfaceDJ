# decman source for SurfaceDJ (Surface Pro 5): `sudo decman --source source_surface.py`
# Keep this file to imports, settings and registration: decman exec()s it, so
# classes or functions defined here can't see its imports. Modules live in their own files.
import os
import sys

sys.dont_write_bytecode = True  # decman runs as root: no root-owned __pycache__/

import decman
from decman.extras.users import UserManager

import unattended
from base import Base
from session import Session
from surface import Surface

USER = "joris"

# Build AUR packages as the user, so signed sources are checked against their keyring
decman.aur.makepkg_user = USER
os.environ["GNUPGHOME"] = f"/home/{USER}/.gnupg"

# No questions: pacman --noconfirm, no PKGBUILD review (updates run from the ⚙ menu)
unattended.apply()

users = UserManager()
users.add_user_to_group(USER, "realtime")  # realtime-privileges (Base): low-latency audio

decman.modules += [Base(), Surface(), Session(user=USER, scale=2), users]
