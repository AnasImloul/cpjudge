from .....infra.storage.meta import read_meta
from .....infra.storage.paths import is_built
from .....infra.storage.status import load_status
from .....infra.storage.workspace import find_workspace, problem_dirs
from .....judging.timer.session import active_seconds
from ...term import bold, cyan, dim, fmt_dur, green, red, yellow


def problem_status(d):
    st = load_status(d)
    best = min((h["active"] for h in st.get("history", [])), default=None)
    if st.get("solved"):
        status = green("solved") + dim(f" ({', '.join(st.get('solved_langs', []))})")
        if best is not None:
            status += dim(f" best {fmt_dur(best)}")
    elif st.get("session"):
        status = cyan(f"in progress {fmt_dur(active_seconds(st['session']))}")
    elif st.get("attempts"):
        status = yellow(f"tried x{st['attempts']}") + dim(f" (last: {st.get('last')})")
    else:
        status = dim("new")
    return status + ("" if is_built(d) else red(" [not built]"))


def cmd_list(args):
    rows = []
    for d in problem_dirs(find_workspace().problems):
        meta = read_meta(d)
        rows.append((d.name, meta.get("difficulty", "?"), meta.get("title", ""), problem_status(d)))
    if not rows:
        print("no problems yet")
        return 0
    w = max(len(r[0]) for r in rows)
    for slug, diff, title, status in rows:
        print(f"{bold(slug.ljust(w))}  {str(diff):<6}  {title}  {status}")
    return 0


def register(sub):
    p = sub.add_parser("list", help="list problems and your status")
    p.set_defaults(fn=cmd_list)
