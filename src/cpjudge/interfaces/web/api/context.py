import re
import threading

from ....core.errors import JudgeError
from ....infra.langs.registry import lang_for, load_langs

SLUG = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")


class Problem:
    """One problem folder, resolved from a request."""

    def __init__(self, pdir):
        self.pdir = pdir

    def solution(self, name):
        """Validate a solution file name from the client. Returns (path, lang)."""
        if not re.fullmatch(r"solution\.[A-Za-z0-9]+", name or ""):
            raise JudgeError(f"not a solution file: {name!r}")
        path = self.pdir / name
        lang, _ = lang_for(path, load_langs())
        return path, lang


class Context:
    """Per-server state: the workspace's problems folder, and a lock so only one compile/judge job runs at a time."""

    def __init__(self, workspace, initial=None):
        self.problems = workspace.problems.resolve()
        self.name = workspace.name
        self.initial = initial
        self.lock = threading.Lock()
        self.port = None
        self.token = None
        self.signins = {}

    def problem(self, params):
        """The problem a request names (`problem` in a body, `p` in a query), confined to the workspace."""
        slug = params.get("problem") or params.get("p") or ""
        pdir = (self.problems / slug).resolve() if SLUG.fullmatch(slug) else None
        if pdir is None or pdir.parent != self.problems or not (pdir / "problem.toml").exists():
            raise JudgeError(f"no problem named {slug!r} in this workspace")
        return Problem(pdir)
