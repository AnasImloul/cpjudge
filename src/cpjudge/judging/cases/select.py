import fnmatch
import re

from ...core.errors import JudgeError
from ...infra.storage.paths import is_remote, list_tests
from .mytests import prepare_mytests
from .test import sample_tests, tests_from


def case_groups(pdir, meta, langs):
    """All runnable cases as [(group, tests)]; invalid mytests are left out. An imported problem's hidden tests
    and mytests have no local expected output, so only its samples can run one by one."""
    if is_remote(pdir):
        return [("samples", sample_tests(pdir))]
    mine, _ = prepare_mytests(pdir, meta, langs, check_user_outputs=False)
    return [("samples", sample_tests(pdir)), ("mytests", mine),
            ("hidden", tests_from(list_tests(pdir, "correct"))), ("load", tests_from(list_tests(pdir, "load")))]


def match_cases(groups, patterns):
    """Resolve names, globs, and sample shorthands (s3, 3) to [(group, test)]."""
    tests = [(g, t) for g, ts in groups for t in ts]
    by_name = {t.name.lower(): (g, t) for g, t in tests}
    picked = []
    for pat in patterns:
        p = pat.lower()
        cands = [p, f"my-{p}"]
        m = re.fullmatch(r"(?:s|sample)?-?(\d+)", p)
        if m:
            cands.insert(1, f"sample-{int(m.group(1))}")
        hits = [by_name[c] for c in cands if c in by_name][:1]
        if not hits:
            hits = [(g, t) for g, t in tests if fnmatch.fnmatch(t.name.lower(), p)]
        if not hits:
            raise JudgeError(f"no test case matches '{pat}'. List them with `judge test -l` "
                             "(invalid mytests are skipped; see `judge validate`).")
        picked += [h for h in hits if h not in picked]
    return picked
