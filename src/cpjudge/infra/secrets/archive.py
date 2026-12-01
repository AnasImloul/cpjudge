import io
import tarfile

SKIP = {"stress_fail.in", "__pycache__", ".DS_Store"}


def pack(root):
    """A folder as gzipped tar bytes (relative paths), minus scratch files."""
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as tar:
        for f in sorted(root.rglob("*")):
            if f.is_file() and not SKIP & set(f.relative_to(root).parts):
                tar.add(f, arcname=f.relative_to(root).as_posix(), recursive=False)
    return buf.getvalue()


def unpack(data):
    """{relative path: bytes} from pack()'s output."""
    out = {}
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tar:
        for member in tar.getmembers():
            if member.isfile():
                out[member.name] = tar.extractfile(member).read()
    return out
