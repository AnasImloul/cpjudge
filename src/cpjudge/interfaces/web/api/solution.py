from ....infra.langs.registry import load_langs, resolve_lang
from ....infra.langs.templates import TEMPLATES
from ....infra.storage.solutions import create_solution
from ....judging.signature.program import function_mode, starter


def mtime(path):
    """Modification time as a string (nanoseconds overflow JavaScript numbers)."""
    return str(path.stat().st_mtime_ns) if path.exists() else None


def is_function(pdir, path):
    """Whether the file is a function-style solution (so the generated harness and prelude apply)."""
    return path.exists() and function_mode(pdir, path, load_langs()) is not None


def payload(pdir, path, lang):
    return {"file": path.name, "lang": lang, "code": path.read_text(errors="replace"), "mtime": mtime(path),
            "function": is_function(pdir, path)}


def load(ctx, params):
    problem = ctx.problem(params)
    path, lang = problem.solution(params["file"])
    return payload(problem.pdir, path, lang)


def save(ctx, params):
    """Write the editor's code. With `base` (the mtime the editor loaded) and no `force`,
    refuse to clobber a file that changed on disk since."""
    problem = ctx.problem(params)
    path, _ = problem.solution(params["file"])
    current = mtime(path)
    if params.get("base") and current and params["base"] != current and not params.get("force"):
        return {"conflict": True, "mtime": current}
    path.write_text(params["code"])
    return {"conflict": False, "mtime": mtime(path), "function": is_function(problem.pdir, path)}


def open_lang(ctx, params):
    """Switch language: open solution.<ext> for it, creating it from the starter template if needed."""
    pdir = ctx.problem(params).pdir
    langs = load_langs()
    lang = resolve_lang(params["lang"], langs)
    path = pdir / f"solution{langs[lang]['ext'][0]}"
    if not path.exists():
        create_solution(pdir, lang, langs, template=starter(pdir, lang))
    return payload(pdir, path, lang)


def starter_code(ctx, params):
    """The starter for a language: the io.toml function when there is one, else the full-program template."""
    langs = load_langs()
    lang = resolve_lang(params["lang"], langs)
    code = starter(ctx.problem(params).pdir, lang)
    return {"lang": lang, "code": code if code is not None else TEMPLATES.get(lang, "")}
