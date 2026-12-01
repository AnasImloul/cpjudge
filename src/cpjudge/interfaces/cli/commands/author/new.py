from .....authoring.scaffold.create import create_problem


def cmd_new(args):
    pdir = create_problem(args.slug, args.title, args.difficulty, args.source)
    print(f"created {pdir}")
    return 0


def register(sub):
    p = sub.add_parser("new", help="[author] scaffold a new problem")
    p.add_argument("slug")
    p.add_argument("--title")
    p.add_argument("--difficulty", default="medium")
    p.add_argument("--source")
    p.set_defaults(fn=cmd_new)
