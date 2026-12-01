from .....accounts.login import logout, whoami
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


def register(sub):
    p = sub.add_parser("whoami", help="show who you're signed in as")
    p.set_defaults(fn=cmd_whoami)
    p = sub.add_parser("logout", help="sign out of the judge server")
    p.set_defaults(fn=cmd_logout)
