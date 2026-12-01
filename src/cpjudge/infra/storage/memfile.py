from pathlib import PurePosixPath


class MemFile:
    """In-memory file content with the parts of the Path API the judge uses (e.g. an expected output the server
    sent back)."""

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
        return str(self._path)
