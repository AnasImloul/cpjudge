"""OAuth 2.0 PKCE (S256) and state values for the loopback redirect flow."""
import base64
import hashlib
import secrets


def _b64(raw):
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode()


def new_verifier():
    return _b64(secrets.token_bytes(48))


def challenge(verifier):
    return _b64(hashlib.sha256(verifier.encode()).digest())


def new_state():
    return secrets.token_urlsafe(24)
