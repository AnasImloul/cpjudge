"""Where this machine's master key lives: the OS key store when there is one, else a private file.

macOS: the login Keychain (`security`). Linux: the Secret Service (`secret-tool`).
Fallback (and JUDGE_KEYSTORE=file): $XDG_CONFIG_HOME/judge/key, readable by the owner only.
JUDGE_KEY_FILE overrides the fallback's path."""
import os
import platform
import shutil
import subprocess
from pathlib import Path

from ...core.errors import JudgeError

SERVICE, ACCOUNT = "cp-judge", "master-key"


def _run(cmd, stdin=None):
    return subprocess.run(cmd, input=stdin, capture_output=True, text=True, timeout=15)


class Keychain:
    name = "macOS Keychain"

    def get(self):
        r = _run(["security", "find-generic-password", "-s", SERVICE, "-a", ACCOUNT, "-w"])
        return bytes.fromhex(r.stdout.strip()) if r.returncode == 0 and r.stdout.strip() else None

    def put(self, key):
        r = _run(["security", "add-generic-password", "-U", "-s", SERVICE, "-a", ACCOUNT, "-l", "cp judge", "-w", key.hex()])
        if r.returncode != 0:
            raise OSError(r.stderr.strip())


class SecretService:
    name = "Secret Service (secret-tool)"

    def get(self):
        r = _run(["secret-tool", "lookup", "service", SERVICE, "account", ACCOUNT])
        return bytes.fromhex(r.stdout.strip()) if r.returncode == 0 and r.stdout.strip() else None

    def put(self, key):
        r = _run(["secret-tool", "store", "--label=cp judge", "service", SERVICE, "account", ACCOUNT], stdin=key.hex())
        if r.returncode != 0:
            raise OSError(r.stderr.strip())


class KeyFile:
    def __init__(self):
        base = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")
        self.path = Path(os.environ.get("JUDGE_KEY_FILE") or base / "judge" / "key")
        self.name = f"key file {self.path}"

    def get(self):
        return bytes.fromhex(self.path.read_text().strip()) if self.path.exists() else None

    def put(self, key):
        self.path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        fd = os.open(self.path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "w") as f:
            f.write(key.hex())


def stores():
    forced = os.environ.get("JUDGE_KEYSTORE")
    if forced == "file":
        return [KeyFile()]
    out = []
    if platform.system() == "Darwin" and shutil.which("security"):
        out.append(Keychain())
    elif platform.system() == "Linux" and shutil.which("secret-tool"):
        out.append(SecretService())
    return out + [KeyFile()]


def master_key(create=False):
    """Returns (key, store_name). Creates and stores a new key only when `create`."""
    candidates = stores()
    for store in candidates:
        try:
            key = store.get()
        except (OSError, ValueError, subprocess.SubprocessError):
            continue
        if key:
            return key, store.name
    if not create:
        raise JudgeError("this machine has no judge key, so sealed tests can't be opened "
                         "(problems only open on the machine that sealed them)")
    key = os.urandom(32)
    for store in candidates:
        try:
            store.put(key)
            if store.get() == key:
                return key, store.name
        except (OSError, ValueError, subprocess.SubprocessError):
            continue
    raise JudgeError("couldn't store a judge key in any key store")
