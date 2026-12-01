from pathlib import Path

from .....authoring.publish.publish import publish
from .....authoring.publish.pull import pull
from .....infra.storage.paths import find_problem
from .....infra.storage.workspace import find_workspace
from ...term import dim, green


def cmd_publish(args):
    pdir = find_problem()
    r = publish(pdir, args.server, shared=args.shared, keep=args.keep)
    print(green(f"published {r['slug']} v{r['version']} ({r['tests']} hidden tests, {r['visibility']}) to {r['server']}"))
    if not args.keep:
        print(dim("the answers and author files are now only on the server; `judge pull` brings them back to edit"))
    return 0


def cmd_pull(args):
    target = Path(args.to).expanduser().resolve() if args.to else find_workspace().problems / args.slug
    version = pull(target, args.slug, args.force)
    print(green(f"pulled the author copy of {args.slug} v{version} into {target}"))
    print(dim("edit, `judge build`, `judge check`, then `judge publish` uploads the next version"))
    return 0


def register(sub):
    p = sub.add_parser("publish", help="[author] upload this problem to the server (then only the server has its answers)")
    p.add_argument("--shared", action="store_true", help="everyone on the server's allowlist can import it (default: only admins)")
    p.add_argument("--keep", action="store_true", help="keep the answers and author files here too")
    p.add_argument("--server", help="server to publish to (default: the one you're signed in to)")
    p.set_defaults(fn=cmd_publish)
    p = sub.add_parser("pull", help="[author] download a published problem's author files to edit it")
    p.add_argument("slug")
    p.add_argument("--to", help="folder to write (default: the problem's folder in this workspace)")
    p.add_argument("--force", action="store_true", help="overwrite author files already there")
    p.set_defaults(fn=cmd_pull)
