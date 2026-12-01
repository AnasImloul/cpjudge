"""Problem bundles: a problem's public files as a .tar.gz (statement, problem.toml, io.toml, samples, validator,
hidden inputs). Expected outputs and the reference solution are never in a bundle."""
import io
import tarfile
from pathlib import PurePosixPath

from ...core.errors import JudgeError

MAX_TOTAL = 300 * 1024 * 1024


def pack(files):
    """{relative posix path: bytes} -> deterministic gzipped tar bytes."""
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as tar:
        for name in sorted(files):
            info = tarfile.TarInfo(name)
            info.size, info.mode, info.mtime = len(files[name]), 0o644, 0
            tar.addfile(info, io.BytesIO(files[name]))
    return buf.getvalue()


def unpack(data):
    """The bundle's files as {relative path: bytes}. Rejects anything but plain files with safe relative paths."""
    out, total = {}, 0
    try:
        with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tar:
            for m in tar.getmembers():
                path = PurePosixPath(m.name)
                if not m.isfile() or path.is_absolute() or ".." in path.parts or not path.parts:
                    raise JudgeError(f"unsafe entry in problem bundle: {m.name!r}")
                total += m.size
                if total > MAX_TOTAL:
                    raise JudgeError("problem bundle is too large")
                out[path.as_posix()] = tar.extractfile(m).read()
    except tarfile.TarError as e:
        raise JudgeError(f"damaged problem bundle: {e}") from None
    return out
