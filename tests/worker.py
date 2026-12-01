"""Runs the real Worker (server/) under `wrangler dev` with a throwaway local D1, pointed at a FakeGitHub."""
import os
import shutil
import socket
import subprocess
import time
import urllib.request
from pathlib import Path

from tests.fake_github import CLIENT_ID, CLIENT_SECRET
from tests.support import ROOT

SERVER = ROOT / "server"
WRANGLER = SERVER / "node_modules" / ".bin" / "wrangler"


def available():
    return WRANGLER.exists() and shutil.which("node") is not None


def _free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class LocalWorker:
    def __init__(self, tmp, github, allowed="alice,bob", admins="alice"):
        self.state, self.port = Path(tmp) / "d1", _free_port()
        self.url = f"http://127.0.0.1:{self.port}"
        env = {**os.environ, "CI": "1", "WRANGLER_SEND_METRICS": "false", "NO_COLOR": "1"}
        subprocess.run([str(WRANGLER), "d1", "migrations", "apply", "DB", "--local", "--persist-to", str(self.state)],
                       cwd=SERVER, env=env, check=True, capture_output=True, timeout=180)
        vars_ = {"GITHUB_CLIENT_ID": CLIENT_ID, "GITHUB_CLIENT_SECRET": CLIENT_SECRET, "GITHUB_WEB": github.url,
                 "GITHUB_API": github.url, "ALLOWED_USERS": allowed, "ADMIN_USERS": admins}
        cmd = [str(WRANGLER), "dev", "--ip", "127.0.0.1", "--port", str(self.port), "--persist-to", str(self.state),
               "--show-interactive-dev-session=false"]
        for k, v in vars_.items():
            cmd += ["--var", f"{k}:{v}"]
        self.log = open(Path(tmp) / "wrangler.log", "w")
        self.proc = subprocess.Popen(cmd, cwd=SERVER, env=env, stdout=self.log, stderr=subprocess.STDOUT)
        self._wait()

    def _wait(self, timeout=90):
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            if self.proc.poll() is not None:
                raise RuntimeError(f"wrangler dev exited; see {self.log.name}")
            try:
                with urllib.request.urlopen(self.url + "/api/health", timeout=2):
                    return
            except OSError:
                time.sleep(0.5)
        raise RuntimeError("wrangler dev didn't start in time")

    def stop(self):
        self.proc.terminate()
        try:
            self.proc.wait(15)
        except subprocess.TimeoutExpired:
            self.proc.kill()
        self.log.close()
