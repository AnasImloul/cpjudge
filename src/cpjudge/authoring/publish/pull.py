"""`judge pull`: rebuild a published problem's full author folder from the server (admins only): the bundle's
public files and hidden inputs, the expected outputs, and the author package (.judge sources, full problem.toml)."""
import gzip
import json
import re
import shutil

from ...core.errors import JudgeError
from ...infra.remote.packs import unpack
from ...infra.remote.session import signed_in
from ...infra.storage.paths import REMOTE, is_remote, judge_dir
from ...judging.remote.importer import TOP, download_bundle

TEST = re.compile(r"tests/(correct|load)/([\w.-]+)\.in")


def author_folder(remote, slug):
    """{path relative to the problem folder: bytes} of the complete author copy."""
    bundle, version = download_bundle(remote, slug)
    author = unpack(remote.download(f"/api/problems/{slug}/author")[0])
    expected = json.loads(gzip.decompress(remote.download(f"/api/problems/{slug}/answers")[0]))["expected"]
    files = {name: data for name, data in bundle.items() if TOP.fullmatch(name)}
    for name, data in bundle.items():
        m = TEST.fullmatch(name)
        if m:
            files[f".judge/{name}"] = data
            files[f".judge/tests/{m[1]}/{m[2]}.out"] = expected[f"{m[1]}/{m[2]}"].encode()
    files.update(author)
    return files, version


def pull(target, slug, force=False):
    """Writes the author copy into `target` (created if missing). An imported problem there is turned back into an
    author copy, keeping your solutions, mytests and progress. Returns the version pulled."""
    remote = signed_in(timeout=300)
    files, version = author_folder(remote, slug)
    if target.exists() and (target / "problem.toml").exists() and not is_remote(target) and not force:
        raise JudgeError(f"{target} already has author files; use --force to overwrite them")
    for path in (target / REMOTE, target / "samples", judge_dir(target), target / ".build"):
        shutil.rmtree(path, ignore_errors=True)
    for name, data in files.items():
        dest = target / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
    return version
