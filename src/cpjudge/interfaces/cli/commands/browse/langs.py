import shutil

from .....core.config import USER_LANGS
from .....infra.langs.registry import load_langs
from ...term import dim, green, red


def cmd_langs(args):
    langs = load_langs()
    for name, spec in langs.items():
        tool = (spec.get("compile") or spec["run"])[0]
        have = shutil.which(tool) or (tool.startswith("{") and "built")
        mark = green("ok") if have else red("missing " + tool)
        print(f"{name:<8} {', '.join(spec['ext']):<18} {mark}")
    print(dim(f"add or override languages in {USER_LANGS}"))
    return 0


def register(sub):
    p = sub.add_parser("langs", help="list supported languages")
    p.set_defaults(fn=cmd_langs)
