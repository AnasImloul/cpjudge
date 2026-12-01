import hashlib
import json
import shutil
import subprocess
from pathlib import Path

from ...core.config import AUTHOR_TIMEOUT
from ...core.errors import CompileError
from ..langs.registry import lang_for
from ..storage.sealed import build_root
from .runner import run_cmd


class Program:
    """A source file in any configured language: compiled once (cached by content), then run.

    `transform(source_text) -> (file_name, text)` builds and runs a generated file instead of
    `src` itself (used to append a parsing harness to a function-only solution)."""

    def __init__(self, src, pdir, langs, transform=None):
        self.src = Path(src).resolve()
        self.lang, self.spec = lang_for(self.src, langs)
        self.pdir = pdir
        self.transform = transform
        self.alias = None
        self.cmd = None

    def build(self):
        """Compile if needed. Returns (ok, compiler_output)."""
        raw = self.src.read_bytes()
        generated = self.transform(raw.decode(errors="replace")) if self.transform else None
        extra = generated[1].encode() if generated else b""
        digest = hashlib.sha1(raw + json.dumps(self.spec).encode() + extra).hexdigest()[:12]
        bindir = build_root(self.pdir, self.src) / f"{self.src.stem}-{self.lang}-{digest}"
        binpath = bindir / self.src.stem
        run_src = bindir / "src" / generated[0] if generated else self.src
        self.alias = (str(run_src).encode(), str(self.src).encode()) if generated else None
        fmt = {"src": str(run_src), "bin": str(binpath), "bindir": str(bindir)}
        self.cmd = [a.format(**fmt) for a in self.spec["run"]]
        if "compile" not in self.spec:
            if generated:
                _write(run_src, generated[1])
            return True, ""
        stamp = bindir / ".ok"
        if stamp.exists():
            return True, ""
        shutil.rmtree(bindir, ignore_errors=True)
        bindir.mkdir(parents=True)
        if generated:
            _write(run_src, generated[1])
        cmd = [a.format(**fmt) for a in self.spec["compile"]]
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=AUTHOR_TIMEOUT)
        except FileNotFoundError:
            return False, f"compiler not found: {cmd[0]}"
        if r.returncode != 0:
            return False, self.unalias((r.stdout + r.stderr).strip())
        stamp.touch()
        return True, self.unalias((r.stderr or "").strip())

    def run(self, stdin_data, timeout, args=()):
        r = run_cmd(self.cmd + list(args), stdin_data, timeout, cwd=self.src.parent)
        if self.alias and r.err:
            r.err = r.err.replace(*self.alias)
        return r

    def unalias(self, text):
        """Show the user's file, not the generated one, in compiler messages."""
        return text.replace(*(x.decode() for x in self.alias)) if self.alias else text


def compiled(src, pdir, langs, label):
    """Build a Program for `src`, raising CompileError if it doesn't compile."""
    prog = Program(src, pdir, langs)
    ok, msg = prog.build()
    if not ok:
        raise CompileError(label, msg)
    return prog


def _write(path, text):
    if not path.exists() or path.read_text() != text:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
