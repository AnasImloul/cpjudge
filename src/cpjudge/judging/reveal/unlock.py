"""An AC submit signs the problem as solved with this machine's key, so editing .status.json by hand
doesn't unlock the reference. Unsealed problems (still being authored) have their ref in plain sight."""
import hashlib
import hmac

from ...infra.secrets.keystore import master_key
from ...infra.storage.sealed import is_sealed
from ...infra.storage.status import load_status


def signature(pdir):
    msg = f"solved:{pdir.name}".encode()
    return hashlib.blake2b(msg, key=master_key()[0], digest_size=16, person=b"cp-judge-solved").hexdigest()


def sign_solved(st, pdir):
    if is_sealed(pdir):
        st["solved_sig"] = signature(pdir)


def is_unlocked(pdir):
    if not is_sealed(pdir):
        return True
    sig = load_status(pdir).get("solved_sig")
    return isinstance(sig, str) and hmac.compare_digest(sig, signature(pdir))
