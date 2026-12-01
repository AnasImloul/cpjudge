"""Where this machine's secrets live: the OS key store when there is one, else private files.

Two secrets: the master key that seals problems (account "master-key") and the server session ("session").
macOS: the login Keychain (`security`). Linux: the Secret Service (`secret-tool`).
Fallback (and JUDGE_KEYSTORE=file): $XDG_CONFIG_HOME/judge/key, readable by the owner only, with other
accounts beside it (key.session). JUDGE_KEY_FILE overrides the fallback's path."""
import os
import platform
import shutil
import subprocess
from pathlib import Path

from ...core.errors import JudgeError

SERVICE, ACCOUNT = "cp-judge", "master-key"
ERRORS = (OSError, ValueError, subprocess.SubprocessError)


def _run(cmd, stdin=None):
    return subprocess.run(cmd, input=stdin, capture_output=True, text=True, timeout=15)


class Keychain:
    name = "macOS Keychain"

    def get(self, account):
        r = _run(["security", "find-generic-password", "-s", SERVICE, "-a", account, "-w"])
        return (r.stdout.strip() or None) if r.returncode == 0 else None

    def put(self, account, value):
        r = _run(["security", "add-generic-password", "-U", "-s", SERVICE, "-a", account, "-l", "cp judge", "-w", value])
        if r.returncode != 0:
            raise OSError(r.stderr.strip())

    def delete(self, account):
        _run(["security", "delete-generic-password", "-s", SERVICE, "-a", account])


class SecretService:
    name = "Secret Service (secret-tool)"

    def get(self, account):
        r = _run(["secret-tool", "lookup", "service", SERVICE, "account", account])
        return (r.stdout.strip() or None) if r.returncode == 0 else None

    def put(self, account, value):
        r = _run(["secret-tool", "store", "--label=cp judge", "service", SERVICE, "account", account], stdin=value)
        if r.returncode != 0:
            raise OSError(r.stderr.strip())

    def delete(self, account):
        _run(["secret-tool", "clear", "service", SERVICE, "account", account])


class KeyFile:
    def __init__(self):
        base = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")
        self.path = Path(os.environ.get("JUDGE_KEY_FILE") or base / "judge" / "key")
        self.name = f"key file {self.path}"

    def file(self, account):
        return self.path if account == ACCOUNT else self.path.with_name(f"{self.path.name}.{account}")

    def get(self, account):
        f = self.file(account)
        return (f.read_text().strip() or None) if f.exists() else None

    def put(self, account, value):
        """Owner-only write. The master key file is created once and never overwritten (that would lock out
        every problem sealed with it); other accounts are replaced atomically."""
        f = self.file(account)
        f.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        target = f if account == ACCOUNT else f.with_name(f.name + ".tmp")
        flags = os.O_WRONLY | os.O_CREAT | (os.O_EXCL if account == ACCOUNT else os.O_TRUNC)
        with os.fdopen(os.open(target, flags, 0o600), "w") as out:
            out.write(value)
        if target != f:
            target.replace(f)

    def delete(self, account):
        if account != ACCOUNT:
            self.file(account).unlink(missing_ok=True)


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


def read_secret(account):
    """(value, store_name) from the first store holding `account`, else (None, None)."""
    for store in stores():
        try:
            value = store.get(account)
        except ERRORS:
            continue
        if value:
            return value, store.name
    return None, None


def write_secret(account, value):
    """Saves `value` in the first store that takes it and reads it back. Returns the store's name."""
    for store in stores():
        try:
            store.put(account, value)
            if store.get(account) == value:
                return store.name
        except ERRORS:
            continue
    raise JudgeError("couldn't save to any key store")


def delete_secret(account):
    """Removes `account` from every store. The master key is never deleted."""
    if account == ACCOUNT:
        raise JudgeError("refusing to delete the master key")
    for store in stores():
        try:
            store.delete(account)
        except ERRORS:
            continue


def master_key(create=False):
    """Returns (key, store_name). Creates and stores a new key only when `create`."""
    value, store = read_secret(ACCOUNT)
    if value:
        return bytes.fromhex(value), store
    if not create:
        raise JudgeError("this machine has no judge key, so sealed tests can't be opened "
                         "(problems only open on the machine that sealed them)")
    key = os.urandom(32)
    return key, write_secret(ACCOUNT, key.hex())
