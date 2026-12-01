import hashlib

from ...core.config import AUTHOR_TIMEOUT
from ...core.errors import JudgeError
from ...infra.process.runner import describe_exit
from ...infra.storage.paths import find_judge_file
from ..signature.program import compiled_solution


def compile_ref(pdir, langs):
    """The reference solution, built like a user's: a function-style ref gets the generated stdin harness."""
    return compiled_solution(pdir, find_judge_file(pdir, "ref"), langs)


def produce_output(ref, data, label):
    """Run the reference solution. Returns (output_bytes, elapsed_seconds)."""
    r = ref.run(data, AUTHOR_TIMEOUT)
    if r.code != 0 or r.timed_out:
        raise JudgeError(f"ref failed on {label} ({'timeout' if r.timed_out else describe_exit(r.code)}):\n"
                         + r.err.decode(errors="replace")[:3000])
    return r.out, r.elapsed


def cached_output(pdir, ref, data, label):
    """Path to ref's output for `data`, computed once and cached by content hash."""
    cache = pdir / ".build" / "mytests"
    cache.mkdir(parents=True, exist_ok=True)
    exp = cache / (hashlib.sha1(data).hexdigest()[:16] + ".out")
    if not exp.exists():
        out, _ = produce_output(ref, data, label)
        exp.write_bytes(out)
    return exp
