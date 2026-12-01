from ...core.config import AUTHOR_TIMEOUT
from ...core.errors import JudgeError
from ...infra.process.program import compiled
from ...infra.storage.paths import find_judge_file


def get_validator(pdir, langs):
    src = find_judge_file(pdir, "validate", required=False)
    if not src:
        raise JudgeError("missing .judge/validate.<ext> (every problem needs an input validator)")
    return compiled(src, pdir, langs, "validate")


def run_validator(validator, data):
    """Returns (ok, message)."""
    r = validator.run(data, AUTHOR_TIMEOUT)
    msg = (r.out + r.err).decode(errors="replace").strip()
    return r.code == 0 and not r.timed_out, msg
