"""Shared helpers: run the CLI in a subprocess against a throwaway copy of the examples, with its own key file."""
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
EXAMPLES = ROOT / "examples"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

SKIP = shutil.ignore_patterns(".build", ".status.json", "solution.*", "mytests", "__pycache__")


def key_env(tmp):
    """Environment that keeps the judge's key in a private file instead of the OS key store."""
    return {"JUDGE_KEYSTORE": "file", "JUDGE_KEY_FILE": str(Path(tmp) / "judge-key")}


class Sandbox:
    """A temporary copy of the examples workspace. Use as a context manager."""

    def __enter__(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="cpjudge-test-"))
        self.ws = self.tmp / "examples"
        shutil.copytree(EXAMPLES, self.ws, ignore=SKIP)
        self.env = {**os.environ, "PYTHONPATH": str(SRC), "NO_COLOR": "1", **key_env(self.tmp)}
        self.env.pop("FORCE_COLOR", None)
        self.env.pop("CP_HOME", None)
        return self

    def __exit__(self, *exc):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def problem(self, slug):
        return self.ws / slug

    def judge(self, *args, cwd=None, timeout=300, env=None):
        """Run `judge <args>` and return the CompletedProcess (stdout and stderr merged into .out)."""
        r = subprocess.run([sys.executable, "-m", "cpjudge", *args], cwd=cwd or self.ws, env=env or self.env,
                           capture_output=True, text=True, timeout=timeout)
        r.out = r.stdout + r.stderr
        return r

    def use_ref_as_solution(self, slug):
        """The examples ship their .judge/ folder and their refs are function-style, so a ref is a correct user solution."""
        pdir = self.problem(slug)
        shutil.copy(pdir / ".judge" / "ref.py", pdir / "solution.py")
        return pdir


def toolchain_ok(spec):
    """Whether the compiler and runtime a language needs are installed."""
    tools = [cmd[0] for cmd in (spec.get("compile"), spec["run"]) if cmd]
    return all(t.startswith("{") or shutil.which(t) for t in tools)
