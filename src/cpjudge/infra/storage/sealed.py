"""Sealed problems: .judge/ encrypted into .judge.sealed (see `judge seal`).

Test data is decrypted into memory and served as MemFile objects (a read-only stand-in for Path).
Programs (ref, validator, ...) must exist on disk to run, so they are written to a private temp
folder that judge_session() deletes when the command or web request ends."""
import shutil
import tempfile
from contextlib import contextmanager
from pathlib import Path, PurePosixPath

from ..secrets import archive, cipher
from ..secrets.keystore import master_key

SEALED = ".judge.sealed"
_files = {}
_session = {"dir": None}


def is_sealed(pdir):
    return (pdir / SEALED).exists() and not (pdir / ".judge").exists()


def sealed_files(pdir):
    """{path inside .judge/: bytes}, decrypted once per process."""
    key = str(pdir.resolve())
    if key not in _files:
        _files[key] = archive.unpack(cipher.unseal(master_key()[0], (pdir / SEALED).read_bytes()))
    return _files[key]


class MemFile:
    """A file inside a sealed archive, with the parts of the Path API the judge uses."""

    def __init__(self, files, name):
        self._files, self._path = files, PurePosixPath(name)

    name = property(lambda self: self._path.name)
    stem = property(lambda self: self._path.stem)
    suffix = property(lambda self: self._path.suffix)

    def exists(self):
        return str(self._path) in self._files

    def read_bytes(self):
        return self._files[str(self._path)]

    def read_text(self, errors="strict"):
        return self.read_bytes().decode(errors=errors)

    def with_suffix(self, suffix):
        return MemFile(self._files, str(self._path.with_suffix(suffix)))

    def __str__(self):
        return f"(sealed) {self._path}"


def sealed_tests(pdir, group):
    files = sealed_files(pdir)
    return [MemFile(files, n) for n in sorted(files) if n.startswith(f"tests/{group}/") and n.endswith(".in")]


def sealed_program(pdir, stem):
    """Names of top-level `stem.*` files, and a function writing one of them to the session folder."""
    files = sealed_files(pdir)
    names = sorted(n for n in files if "/" not in n and PurePosixPath(n).stem == stem)
    return names, lambda name: _materialize(name, files[name])


def scratch_dir(pdir, name):
    """A folder for temporary files that may hold hidden data: the session folder when sealed."""
    d = session_dir() / name if is_sealed(pdir) else pdir / ".build" / name
    d.mkdir(parents=True, exist_ok=True)
    return d


def session_dir():
    if _session["dir"] is None:
        _session["dir"] = Path(tempfile.mkdtemp(prefix="jd-"))
    return _session["dir"]


def build_root(pdir, src):
    """Where to compile `src`: the session folder for decrypted judge files (so no build output or
    generated source lands in the problem folder), else the problem's .build/."""
    d = _session["dir"]
    return d / ".build" if d is not None and Path(src).resolve().is_relative_to(d.resolve()) else pdir / ".build"


def _materialize(name, data):
    path = session_dir() / name
    if not path.exists():
        path.write_bytes(data)
    return path


@contextmanager
def judge_session():
    """Delete anything decrypted to disk when the block ends."""
    try:
        yield
    finally:
        if _session["dir"] is not None:
            shutil.rmtree(_session["dir"], ignore_errors=True)
            _session["dir"] = None
