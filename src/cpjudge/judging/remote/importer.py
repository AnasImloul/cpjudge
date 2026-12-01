"""`judge import`: download a published problem into the workspace. Public files go in the problem folder; hidden
inputs and the validator in .remote/; the server and version are recorded in problem.toml."""
import re
import shutil

from ...core.errors import JudgeError
from ...infra.remote.packs import unpack
from ...infra.remote.session import signed_in
from ...infra.storage.meta import toml_value
from ...infra.storage.paths import REMOTE, is_remote

TOP = re.compile(r"(problem\.md|problem\.toml|io\.toml|samples/[\w.-]+)")
HIDDEN = re.compile(r"(validate\.\w+|tests/(correct|load)/[\w.-]+\.in)")
SLUG = re.compile(r"[a-z0-9][a-z0-9-]{0,63}")


def list_problems():
    return signed_in().get("/api/problems")["problems"]


def install_bundle(pdir, files, server, version):
    """Lay out a problem as imported: public files in the folder, hidden inputs and validator in .remote/, the
    server and version in problem.toml. Replaces earlier bundle files; your solutions, mytests and progress stay."""
    shutil.rmtree(pdir / REMOTE, ignore_errors=True)
    shutil.rmtree(pdir / "samples", ignore_errors=True)
    for name, content in files.items():
        if TOP.fullmatch(name):
            dest = pdir / name
        elif HIDDEN.fullmatch(name):
            dest = pdir / REMOTE / name
        else:
            continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(content)
    if not (pdir / "problem.toml").exists():
        raise JudgeError("the bundle has no problem.toml")
    with open(pdir / "problem.toml", "a") as f:
        f.write(f"remote_server = {toml_value(server)}\nremote_version = {version}\n")


def download_bundle(remote, slug):
    """(files, version) of the problem's current public bundle."""
    if not SLUG.fullmatch(slug):
        raise JudgeError(f"not a problem name: {slug!r}")
    data, headers = remote.download(f"/api/problems/{slug}/bundle")
    return unpack(data), int({k.lower(): v for k, v in headers.items()}["x-problem-version"])


def import_problem(problems_dir, slug, force=False):
    """Returns (problem folder, version). With `force`, refreshes an earlier import, keeping your solutions,
    mytests and progress."""
    remote = signed_in()
    files, version = download_bundle(remote, slug)
    pdir = problems_dir / slug
    if pdir.exists():
        if not (pdir / "problem.toml").exists() or not is_remote(pdir):
            raise JudgeError(f"{pdir} already exists and isn't an imported problem; not touching it")
        if not force:
            raise JudgeError(f"{slug} is already imported; `judge import {slug} --force` updates it")
    install_bundle(pdir, files, remote.base, version)
    return pdir, version
