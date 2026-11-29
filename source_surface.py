# decman source for SurfaceDJ (Surface Pro 5): `sudo decman --source source_surface.py`
# Keep this file to imports and registration: decman exec()s it, so classes or
# functions defined here can't see its imports. Modules live in their own files.
import sys

sys.dont_write_bytecode = True  # decman runs as root: no root-owned __pycache__/

import decman

from base import Base
from session import Session
from surface import Surface

decman.modules += [Base(), Surface(), Session(user="joris", scale=2)]
