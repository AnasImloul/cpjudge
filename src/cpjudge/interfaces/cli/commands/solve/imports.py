from .....infra.storage.workspace import find_workspace
from .....judging.remote.importer import import_problem, list_problems
from ...term import dim, green


def cmd_import(args):
    if args.list or not args.slug:
        problems = list_problems()
        if not problems:
            print("no problems on the server yet")
        for p in problems:
            status = green("solved") if p["solved"] else ""
            print(f"{p['slug']:<28} {p['difficulty']:<7} {p['title']}  {status}")
        return 0
    ws = find_workspace()
    pdir, version = import_problem(ws.problems, args.slug, args.force)
    print(green(f"imported {args.slug} v{version} into {pdir}"))
    print(dim(f"cd {pdir} && judge init <lang>; hidden tests are checked by the server"))
    return 0


def register(sub):
    p = sub.add_parser("import", help="download a problem from the judge server (no slug: list them)")
    p.add_argument("slug", nargs="?")
    p.add_argument("--list", action="store_true", help="list the server's problems")
    p.add_argument("--force", action="store_true", help="update an earlier import (keeps your code and progress)")
    p.set_defaults(fn=cmd_import)
