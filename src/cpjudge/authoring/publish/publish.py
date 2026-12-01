"""`judge publish`: upload a built problem to the server. Public files (statement, samples, validator, hidden
inputs) go in the bundle; expected outputs and the reference solution go to the server's private storage, with
each expected output also hashed for the comparison."""
import gzip
import json
import re
import shutil

from ...core.errors import JudgeError
from ...infra.remote.packs import pack
from ...infra.remote.session import signed_in
from ...infra.storage.meta import read_meta, toml_value
from ...infra.storage.paths import find_judge_file, is_remote, judge_dir, list_tests
from ...judging.checkers.fingerprint import fingerprint, server_checker
from ...judging.remote.importer import install_bundle

SLUG = re.compile(r"[a-z0-9][a-z0-9-]{0,63}")
PUBLIC_META = ("title", "difficulty", "source", "checker", "time_limit", "ref_time", "ref_lang")


def collect(pdir):
    """(manifest, public files, private data) for a built problem."""
    meta = read_meta(pdir)
    checker = server_checker(meta.get("checker", "exact"))
    public = {k: meta[k] for k in PUBLIC_META if k in meta}
    files = {"problem.toml": "".join(f"{k} = {toml_value(v)}\n" for k, v in public.items()).encode()}
    for name in ("problem.md", "io.toml"):
        if (pdir / name).exists():
            files[name] = (pdir / name).read_bytes()
    for f in sorted((pdir / "samples").glob("*")) if (pdir / "samples").is_dir() else []:
        if f.is_file():
            files[f"samples/{f.name}"] = f.read_bytes()
    validator = find_judge_file(pdir, "validate", required=False)
    if validator:
        files[f"validate{validator.suffix}"] = validator.read_bytes()
    tests, expected = [], {}
    for group in ("correct", "load"):
        for inp in list_tests(pdir, group):
            out = inp.with_suffix(".out")
            if not out.exists():
                raise JudgeError(f"tests/{group}/{out.name} is missing; run `judge build` first")
            text = out.read_bytes().decode()
            files[f"tests/{group}/{inp.name}"] = inp.read_bytes()
            tests.append({"group": group, "name": inp.stem, "hash": fingerprint(checker, text)})
            expected[f"{group}/{inp.stem}"] = text
    if not any(t["group"] == "correct" for t in tests):
        raise JudgeError("no hidden tests; run `judge build` first")
    ref = find_judge_file(pdir, "ref")
    manifest = {"title": meta.get("title", pdir.name), "difficulty": meta.get("difficulty", "medium"),
                "checker": checker, "time_limit": float(meta.get("time_limit", 2.0)), "tests": tests}
    return manifest, files, {"expected": expected, "ref": {"file": ref.name, "code": ref.read_text()}}


def author_files(pdir):
    """The author package: every .judge/ source except the generated tests, and the full problem.toml."""
    root = judge_dir(pdir)
    judge = {f.relative_to(root).as_posix(): f.read_bytes() for f in sorted(root.rglob("*")) if f.is_file()}
    skip = lambda name: name.startswith("tests/") or "__pycache__" in name or name.endswith("stress_fail.in")  # noqa: E731
    files = {f".judge/{name}": data for name, data in judge.items() if not skip(name)}
    files["problem.toml"] = (pdir / "problem.toml").read_bytes()
    return files


def publish(pdir, server=None, shared=False, keep=False):
    """Uploads a new version of the problem: public bundle, private answers and the author package. Unless `keep`,
    the folder then becomes the imported version: answers and author files removed, `judge pull` brings them back.
    Returns the server's answer: {slug, version, tests, visibility, server}."""
    if is_remote(pdir):
        raise JudgeError("this problem was imported from a server; publish from the author's copy")
    if not SLUG.fullmatch(pdir.name):
        raise JudgeError(f"the folder name {pdir.name!r} isn't a valid slug (lowercase letters, digits, dashes)")
    manifest, files, private = collect(pdir)
    manifest["visibility"] = "shared" if shared else "private"
    author = author_files(pdir)
    remote = signed_in(server, timeout=300)
    r = remote.upload(f"/api/problems/{pdir.name}", {"manifest": json.dumps(manifest)}, {
        "bundle": ("bundle.tar.gz", pack(files)),
        "private": ("private.json.gz", gzip.compress(json.dumps(private).encode())),
        "author": ("author.tar.gz", pack(author)),
    })
    if not keep:
        install_bundle(pdir, files, remote.base, r["version"])
        for path in (judge_dir(pdir), pdir / ".build"):
            shutil.rmtree(path, ignore_errors=True)
    return r | {"server": remote.base}
