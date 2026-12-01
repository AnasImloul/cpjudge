import shutil

from ...core.errors import JudgeError
from ...infra.process.program import compiled
from ...infra.storage.paths import find_judge_file, judge_dir
from ...judging.cases.reference import produce_output
from ...judging.cases.test import sample_tests
from ...judging.cases.validator import get_validator
from ...judging.checkers.registry import get_checker
from .inputs import gen_input, validate_input
from .samples import render_samples


class _Builder:
    def __init__(self, pdir, meta, langs, ref):
        self.pdir, self.meta, self.ref = pdir, meta, ref
        self.gen = compiled(find_judge_file(pdir, "gen"), pdir, langs, "gen")
        self.validator = get_validator(pdir, langs)
        self.checker = get_checker(pdir, meta, langs)
        self.tests = judge_dir(pdir) / "tests"

    def expect(self, data, label, expected=None, what=""):
        """Validate `data`, run ref on it, and check ref against a hand-written answer if any."""
        validate_input(self.validator, data, label)
        out, t = produce_output(self.ref, data, label)
        if expected is not None and expected.exists():
            ok, msg = self.checker(data.decode(), expected.read_text(), out.decode())
            if not ok:
                raise JudgeError(f"ref disagrees with {what}{expected.name}: {msg}")
        return out, t

    def save(self, group, name, data, out):
        dest = self.tests / group / f"{name}.in"
        dest.write_bytes(data)
        dest.with_suffix(".out").write_bytes(out)


def build_tests(pdir, meta, langs, ref):
    """Regenerate .judge/tests/ and the samples' expected outputs, yielding progress events:
    warn, load (one per load test), and a final built with the counts."""
    b = _Builder(pdir, meta, langs, ref)
    shutil.rmtree(b.tests, ignore_errors=True)
    (b.tests / "correct").mkdir(parents=True)
    (b.tests / "load").mkdir(parents=True)

    samples = sample_tests(pdir)
    if not samples:
        yield {"type": "warn", "msg": "no samples/*.in; the statement will have no examples"}
    for s in samples:
        out, _ = b.expect(s.inp.read_bytes(), f"samples/{s.inp.name}", s.exp, "samples/")
        s.exp.write_bytes(out)
    if not render_samples(pdir):
        yield {"type": "warn", "msg": "problem.md has no samples:begin/end markers; examples not rendered"}

    manual = sorted((judge_dir(pdir) / "manual").glob("*.in"))
    for m in manual:
        data = m.read_bytes()
        out, _ = b.expect(data, m.name, m.with_suffix(".out"), "hand-written ")
        b.save("correct", f"m-{m.stem}", data, out)

    seen = {m.read_bytes() for m in manual} | {s.inp.read_bytes() for s in samples}
    k = 0
    for seed, data in _small_seeds(b, seen):
        k += 1
        out, _ = b.expect(data, f"small seed {seed}")
        b.save("correct", f"r{k:03d}", data, out)

    n_load = int(meta.get("load_tests", 6))
    for i in range(1, n_load + 1):
        data = gen_input(b.gen, "load", i)
        out, t = b.expect(data, f"load seed {i}")
        b.save("load", f"l{i:02d}", data, out)
        yield {"type": "load", "name": f"l{i:02d}", "bytes": len(data), "ref_time": t}

    yield {"type": "built", "samples": len(samples), "manual": len(manual), "random": k, "load": n_load}


def _small_seeds(b, seen):
    """Yield (seed, input) for up to small_tests distinct generated inputs."""
    n_small = int(b.meta.get("small_tests", 40))
    k = 0
    for seed in range(1, n_small * 5 + 1):
        if k >= n_small:
            return
        data = gen_input(b.gen, "small", seed)
        if data in seen:
            continue
        seen.add(data)
        k += 1
        yield seed, data
