from ...core.config import DEFAULT_FACTOR, DEFAULT_FLOOR
from ...core.errors import JudgeError
from ...infra.storage.meta import write_meta
from ...infra.storage.workspace import find_workspace
from .templates import GEN_PY, PROBLEM_MD, REF_PY, VALIDATE_PY


def create_problem(slug, title=None, difficulty="medium", source=None):
    """Scaffold problems/<slug>/ with a statement skeleton and stub .judge files. Returns its path."""
    pdir = find_workspace().problems / slug
    if pdir.exists():
        raise JudgeError(f"{pdir} already exists")
    jd = pdir / ".judge"
    (jd / "manual").mkdir(parents=True)
    (pdir / "samples").mkdir()
    (pdir / "mytests").mkdir()
    title = title or slug.replace("-", " ").title()
    write_meta(pdir, {
        "title": title,
        "difficulty": difficulty,
        "source": source or "",
        "checker": "exact",
        "small_tests": 40,
        "load_tests": 6,
        "time_limit": 2.0,
        "time_factor": DEFAULT_FACTOR,
        "time_floor": DEFAULT_FLOOR,
    })
    (pdir / "problem.md").write_text(PROBLEM_MD.format(title=title))
    (jd / "gen.py").write_text(GEN_PY)
    (jd / "ref.py").write_text(REF_PY)
    (jd / "brute.py").write_text(REF_PY)
    (jd / "validate.py").write_text(VALIDATE_PY)
    return pdir
