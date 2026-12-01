"""Authenticated encryption from the standard library (which has no AES).

A random salt and nonce per message; per-message keys come from BLAKE2b keyed with the master key.
The keystream is SHAKE-256(enc_key || nonce) and the tag is BLAKE2b-MAC over everything before it."""
import hashlib
import hmac
import os

from ...core.errors import JudgeError

MAGIC = b"JSEAL1\n"
SALT = NONCE = TAG = 16


def _keys(master, salt):
    k = hashlib.blake2b(salt, key=master, digest_size=64, person=b"cp-judge-seal").digest()
    return k[:32], k[32:]


def _xor(data, key, nonce):
    stream = hashlib.shake_256(key + nonce).digest(len(data))
    return (int.from_bytes(data, "big") ^ int.from_bytes(stream, "big")).to_bytes(len(data), "big")


def _tag(key, body):
    return hashlib.blake2b(body, key=key, digest_size=TAG).digest()


def seal(master, plaintext):
    salt, nonce = os.urandom(SALT), os.urandom(NONCE)
    enc, mac = _keys(master, salt)
    body = MAGIC + salt + nonce + _xor(plaintext, enc, nonce)
    return body + _tag(mac, body)


def unseal(master, blob):
    head = len(MAGIC) + SALT + NONCE
    if not blob.startswith(MAGIC) or len(blob) < head + TAG:
        raise JudgeError("not a sealed judge file")
    body, tag = blob[:-TAG], blob[-TAG:]
    salt, nonce = body[len(MAGIC):len(MAGIC) + SALT], body[len(MAGIC) + SALT:head]
    enc, mac = _keys(master, salt)
    if not hmac.compare_digest(tag, _tag(mac, body)):
        raise JudgeError("the sealed tests can't be opened: they were sealed on another machine, or the file is damaged")
    return _xor(body[head:], enc, nonce)
