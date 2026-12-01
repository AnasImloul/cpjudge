from ...core.config import AUTHOR_TIMEOUT
from ...core.errors import JudgeError
from ...infra.process.runner import describe_exit
from ...judging.cases.validator import run_validator


def gen_input(gen, mode, seed):
    r = gen.run(b"", AUTHOR_TIMEOUT, args=[mode, str(seed)])
    if r.code != 0 or r.timed_out:
        raise JudgeError(f"gen {mode} {seed} failed ({describe_exit(r.code)}):\n" + r.err.decode(errors="replace"))
    return r.out


def validate_input(validator, data, label):
    ok, msg = run_validator(validator, data)
    if not ok:
        raise JudgeError(f"validator rejected {label}: {msg}")
