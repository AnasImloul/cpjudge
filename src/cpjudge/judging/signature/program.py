import re

from ...core.errors import CompileError
from ...infra.langs.registry import lang_for
from ...infra.process.program import Program
from . import emit
from .langs import TABLES
from .spec import load_spec


def function_mode(pdir, src, langs):
    """(table, spec) when `src` is a function-only solution to a problem with io.toml, else None.
    A file is a full program instead if it reads stdin or defines main; script languages must also
    define the entry point (e.g. `class Solution`), so a script that ignores stdin stays a program."""
    spec = load_spec(pdir)
    if spec is None:
        return None
    table = TABLES.get(lang_for(src, langs)[0])
    text = src.read_text(errors="replace")
    if table is None or table.FULL_PROGRAM.search(text):
        return None
    entry = getattr(table, "ENTRY", None)
    if entry and not re.search(emit.fill(entry, fn=emit.ident(table, spec.function)), text, re.M):
        return None
    return table, spec


def solution_program(pdir, src, langs):
    """A Program for the user's solution, with the generated stdin harness appended in function mode."""
    mode = function_mode(pdir, src, langs)
    if mode is None:
        return Program(src, pdir, langs)
    table, spec = mode
    code = emit.harness(table, spec)
    return Program(src, pdir, langs, transform=lambda user: table.combine(user, code, src.name))


def compiled_solution(pdir, src, langs):
    prog = solution_program(pdir, src, langs)
    ok, msg = prog.build()
    if not ok:
        raise CompileError(src.name, msg)
    return prog


def starter(pdir, lang):
    """LeetCode-style starter code for `lang`, or None (no io.toml, or a language without a table)."""
    spec = load_spec(pdir)
    table = TABLES.get(lang)
    return emit.starter(table, spec) if spec and table else None
