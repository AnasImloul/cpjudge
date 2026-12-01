import sys

from .....accounts.login import delete_account, logout, whoami
from .....core.errors import JudgeError
from .....infra.remote.session import load_session
from ... import term


def cmd_whoami(args):
    server, user = whoami()
    name = f" ({user['name']})" if user.get("name") else ""
    print(f"{user['login']}{name} on {server}")
    return 0


def cmd_logout(args):
    old = logout()
    print(f"Signed out of {old['server']}." if old else "Not signed in.")
    return 0


def cmd_account(args):
    s = load_session()
    if not s:
        raise JudgeError("not signed in; run `judge login`")
    if not args.yes:
        if not sys.stdin.isatty():
            raise JudgeError("run it in a terminal to confirm, or pass --yes")
        print(f"This deletes your account on {s['server']}: your synced solutions, tests, progress and submissions.")
        if input(f"Type {s['login']} to confirm: ").strip() != s["login"]:
            print("Nothing deleted.")
            return 1
    print(term.green(f"Deleted the account {delete_account()} and signed out."))
    return 0


def register(sub):
    p = sub.add_parser("whoami", help="show who you're signed in as")
    p.set_defaults(fn=cmd_whoami)
    p = sub.add_parser("logout", help="sign out of the judge server")
    p.set_defaults(fn=cmd_logout)
    p = sub.add_parser("account", help="manage your account on the server")
    act = p.add_subparsers(dest="action", metavar="<action>", required=True)
    d = act.add_parser("delete", help="delete your account and everything the server holds for it")
    d.add_argument("--yes", action="store_true", help="don't ask for confirmation")
    d.set_defaults(fn=cmd_account)
