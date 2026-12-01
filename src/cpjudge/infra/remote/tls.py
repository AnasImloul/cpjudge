"""HTTPS trust for the judge server: Python's own CA list plus, on macOS, the root certificates an administrator
marked as trusted in the System keychain (corporate TLS proxies install theirs there). curl and browsers trust
those too; Python doesn't see them by default."""
import hashlib
import platform
import plistlib
import re
import shutil
import ssl
import subprocess
import tempfile
from functools import lru_cache
from pathlib import Path

SYSTEM_KEYCHAIN = "/Library/Keychains/System.keychain"
PEM = re.compile(r"-----BEGIN CERTIFICATE-----.+?-----END CERTIFICATE-----", re.S)
TRUST_ROOT, TRUST_AS_ROOT, DENY = 1, 2, 3


def _run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, timeout=15)


def is_trusted(entry):
    """An admin trust-settings entry: no constraints means "always trust"; otherwise trusted as a root unless denied."""
    settings = entry.get("trustSettings") or []
    results = {s.get("kSecTrustSettingsResult", TRUST_ROOT) for s in settings}
    return not settings or (bool(results & {TRUST_ROOT, TRUST_AS_ROOT}) and DENY not in results)


def admin_trusted_certs():
    """PEM certificates from the System keychain that have admin "trust" settings. Empty off macOS."""
    if platform.system() != "Darwin" or not shutil.which("security"):
        return []
    try:
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "trust.plist"
            if _run(["security", "trust-settings-export", "-d", str(f)]).returncode != 0 or not f.exists():
                return []
            trust = plistlib.loads(f.read_bytes()).get("trustList", {})
        r = _run(["security", "find-certificate", "-a", "-p", SYSTEM_KEYCHAIN])
    except (OSError, subprocess.SubprocessError, plistlib.InvalidFileException):
        return []
    trusted = {h.upper() for h, entry in trust.items() if is_trusted(entry)}
    out = []
    for pem in PEM.findall(r.stdout if r.returncode == 0 else ""):
        try:
            if hashlib.sha1(ssl.PEM_cert_to_DER_cert(pem)).hexdigest().upper() in trusted:
                out.append(pem)
        except ValueError:
            continue
    return out


@lru_cache(maxsize=1)
def context():
    ctx = ssl.create_default_context()
    for pem in admin_trusted_certs():
        try:
            ctx.load_verify_locations(cadata=pem)
        except ssl.SSLError:
            continue
    return ctx
