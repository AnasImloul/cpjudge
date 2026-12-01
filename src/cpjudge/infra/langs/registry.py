import tomllib
from pathlib import Path

from ...core.config import USER_LANGS
from ...core.errors import JudgeError

INCLUDE = str(Path(__file__).resolve().parent / "include")

LANGS = {
    "python": {"ext": [".py"], "run": ["python3", "{src}"]},
    "cpp": {
        "ext": [".cpp", ".cc", ".cxx"],
        "compile": ["clang++", "-std=c++20", "-O2", "-I", INCLUDE, "-o", "{bin}", "{src}"],
        "run": ["{bin}"],
    },
    "c": {
        "ext": [".c"],
        "compile": ["clang", "-std=c17", "-O2", "-o", "{bin}", "{src}", "-lm"],
        "run": ["{bin}"],
    },
    "go": {"ext": [".go"], "compile": ["go", "build", "-o", "{bin}", "{src}"], "run": ["{bin}"]},
    "rust": {
        "ext": [".rs"],
        "compile": ["rustc", "-O", "--edition", "2021", "-o", "{bin}", "{src}"],
        "run": ["{bin}"],
    },
    "java": {
        "ext": [".java"],
        "compile": ["javac", "-d", "{bindir}", "{src}"],
        "run": ["java", "-Xss256m", "-cp", "{bindir}", "Main"],
    },
    "js": {"ext": [".js", ".mjs"], "run": ["node", "--stack-size=65500", "{src}"]},
    "ts": {"ext": [".ts"], "run": ["deno", "run", "--quiet", "{src}"]},
    "ruby": {"ext": [".rb"], "run": ["ruby", "{src}"]},
}

ALIASES = {"py": "python", "python3": "python", "c++": "cpp", "cc": "cpp", "golang": "go",
           "rs": "rust", "javascript": "js", "node": "js", "typescript": "ts", "rb": "ruby"}


def load_langs():
    langs = {k: dict(v) for k, v in LANGS.items()}
    if USER_LANGS.exists():
        try:
            user = tomllib.loads(USER_LANGS.read_text())
        except tomllib.TOMLDecodeError as e:
            raise JudgeError(f"{USER_LANGS}: {e}")
        for name, spec in user.get("lang", {}).items():
            langs.setdefault(name, {}).update(spec)
    return langs


def lang_for(path, langs):
    ext = path.suffix.lower()
    for name, spec in langs.items():
        if ext in spec.get("ext", []):
            return name, spec
    raise JudgeError(f"no language configured for '{ext}' files (see `judge langs`)")


def resolve_lang(name, langs):
    """Map a user-typed language name or alias to a configured language."""
    lang = ALIASES.get(name.lower(), name.lower())
    if lang not in langs:
        raise JudgeError(f"unknown language '{name}'. Options: {', '.join(langs)}")
    return lang
