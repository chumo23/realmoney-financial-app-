"""Saved games on this PC. A save holds virtual money and made-up records only.

A save is a pickle, and a pickle can name any function. `_Reader` accepts only the engine's own classes and NumPy's
arrays and generators, so an altered file is refused before anything in it can run.
"""
import hashlib
import io
import os
import pickle
from pathlib import Path

from game import ENGINE, UserError

ALLOWED = {
    ("builtins", "set"), ("builtins", "frozenset"), ("collections", "defaultdict"), ("builtins", "int"), ("numpy", "ndarray"), ("numpy", "dtype"),
    ("numpy._core.multiarray", "_reconstruct"), ("numpy._core.multiarray", "scalar"), ("numpy._core.numeric", "_frombuffer"),
    ("numpy.random._pickle", "__generator_ctor"), ("numpy.random._pickle", "__bit_generator_ctor"), ("numpy.random._pcg64", "PCG64"),
    ("numpy.random.bit_generator", "SeedSequence"), ("numpy.random.bit_generator", "__pyx_unpickle_SeedSequence"),
    ("game.world", "World"),
}
MARK = b"CapitalWorld game 1\n"


def engine_version():
    """Changes whenever a rule of the economy changes."""
    h = hashlib.sha256()
    for path in sorted((ENGINE / "capitalworld_sim").glob("*.py")):
        h.update(path.read_bytes().replace(b"\r\n", b"\n"))
    return h.hexdigest()[:16]


class _Reader(pickle.Unpickler):
    def find_class(self, module, name):
        own = module.startswith("capitalworld_sim.") and name.isidentifier() and name[0].isupper()
        if not own and (module, name) not in ALLOWED:
            raise pickle.UnpicklingError(f"not allowed in a saved game: {module}.{name}")
        found = super().find_class(module, name)
        if own and not (isinstance(found, type) and found.__module__ == module):
            raise pickle.UnpicklingError(f"not allowed in a saved game: {module}.{name}")
        return found


def pack(thing):
    return pickle.dumps(thing, protocol=5)


def unpack(data):
    return _Reader(io.BytesIO(data)).load()


def default_folder():
    base = os.environ.get("LOCALAPPDATA")
    return Path(base) / "CapitalWorldGame" if base else Path.home() / ".capitalworld-game"


class Saves:
    def __init__(self, folder):
        self.folder = Path(folder)
        self.folder.mkdir(parents=True, exist_ok=True)
        self.current, self.earlier = self.folder / "game.save", self.folder / "earlier.save"

    def write(self, world):
        data = pack(world)
        new = self.folder / "game.new"
        with open(new, "wb") as f:
            f.write(MARK + engine_version().encode() + b"\n" + hashlib.sha256(data).hexdigest().encode() + b"\n" + data)
            f.flush()
            os.fsync(f.fileno())
        os.replace(new, self.current)

    def read(self):
        """The saved game and whether the economy's rules have changed since, or None when there is none."""
        if not self.current.exists():
            return None
        try:
            mark, version, check, data = self.current.read_bytes().split(b"\n", 3)
            if mark + b"\n" != MARK or hashlib.sha256(data).hexdigest().encode() != check:
                raise ValueError("damaged")
            world = unpack(data)
        except Exception as error:  # noqa: BLE001
            raise UserError("The saved game can't be opened. Start a new game. The old file is kept as the earlier game.") from error
        return world, version.decode() != engine_version()

    def set_aside(self):
        if self.current.exists():
            os.replace(self.current, self.earlier)

    def swap(self):
        if not self.earlier.exists():
            raise UserError("There is no earlier game.")
        between = self.folder / "game.swap"
        if self.current.exists():
            os.replace(self.current, between)
        os.replace(self.earlier, self.current)
        if between.exists():
            os.replace(between, self.earlier)
