from .....authoring.publish.publish import publish
from .....infra.storage.paths import find_problem
from ...term import dim, green


def cmd_publish(args):
    pdir = find_problem()
    r = publish(pdir, args.server)
    print(green(f"published {r['slug']} v{r['version']} ({r['tests']} hidden tests) to {r['server']}"))
    print(dim(f"others import it with `judge import {r['slug']}`; its answers and reference stay on the server"))
    return 0


def register(sub):
    p = sub.add_parser("publish", help="[author] upload this problem to the judge server")
    p.add_argument("--server", help="server to publish to (default: the one you're signed in to)")
    p.set_defaults(fn=cmd_publish)
