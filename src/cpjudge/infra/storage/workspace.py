"""A workspace: a folder of problems. `judge.toml` in the current folder or a parent defines one:

    problems = "problems"   # folder holding <slug>/problem.toml, relative to judge.toml
    name = "cp"             # optional, shown in the web app
    sync = true             # optional: keep solutions, mytests and progress on the server you're signed in to

Without one, the workspace is the problem's parent folder (inside a problem), else $CP_HOME/problems
when CP_HOME is set, else the current folder."""
import tomllib
from dataclasses import dataclass
from pathlib import Path

from ...core.config import CP_HOME
from ...core.errors import JudgeError

FILE = "judge.toml"


@dataclass
class Workspace:
    problems: Path
    name: str
    sync: bool = False


def find_workspace(start=None):
    here = Path(start or Path.cwd()).resolve()
    chain = [here, *here.parents]
    for d in chain:
        if (d / FILE).is_file():
            return _load(d / FILE)
    for d in chain:
        if (d / "problem.toml").exists():
            return Workspace(d.parent, d.parent.name)
    if CP_HOME is not None:
        return Workspace(CP_HOME / "problems", CP_HOME.name)
    return Workspace(here, here.name)


def _load(f):
    try:
        data = tomllib.loads(f.read_text())
    except tomllib.TOMLDecodeError as e:
        raise JudgeError(f"{f}: {e}")
    problems = (f.parent / data.get("problems", "problems")).resolve()
    if not problems.is_dir():
        raise JudgeError(f"{f}: problems folder {problems} doesn't exist")
    return Workspace(problems, data.get("name") or f.parent.name, data.get("sync") is True)


def problem_dirs(problems):
    return sorted(d for d in problems.iterdir() if (d / "problem.toml").exists()) if problems.is_dir() else []
