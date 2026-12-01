class Test:
    def __init__(self, name, inp, exp=None):
        self.name, self.inp = name, inp
        self.exp = exp or inp.with_suffix(".out")


def tests_from(paths, prefix=""):
    return [Test(prefix + p.stem, p) for p in paths]


def sample_tests(pdir):
    d = pdir / "samples"
    return tests_from(sorted(d.glob("*.in")), "sample-") if d.exists() else []
