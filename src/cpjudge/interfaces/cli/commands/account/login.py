import time
import webbrowser

from .....accounts.login import BrowserLogin, DeviceLogin, resolve_server
from .....core.errors import JudgeError
from ... import term
from ...loopback import receive_redirect


def browser_login(server):
    flow = {}

    def start(redirect_uri):
        flow["login"] = BrowserLogin(server, redirect_uri, "judge cli")
        print(f"Opening GitHub to sign in to {server}.")
        print(term.dim(f"If no browser opens, visit:\n  {flow['login'].authorize_url}"))
        webbrowser.open(flow["login"].authorize_url)

    params = receive_redirect(start)
    if params is None:
        raise JudgeError("timed out waiting for GitHub; run `judge login` again (or `judge login --device`)")
    return flow["login"].finish(params)


def device_login(server):
    flow = DeviceLogin(server, "judge cli")
    print(f"Go to {term.bold(flow.verification_uri)} and enter the code {term.bold(flow.user_code)}")
    deadline = time.monotonic() + flow.expires_in
    while time.monotonic() < deadline:
        time.sleep(flow.interval)
        user = flow.poll()
        if user:
            return user
    raise JudgeError("the code expired; run `judge login --device` again")


def cmd_login(args):
    server = resolve_server(args.server)
    user = device_login(server) if args.device else browser_login(server)
    print(term.green(f"Signed in to {server} as {user['login']}."))
    return 0


def register(sub):
    p = sub.add_parser("login", help="sign in to a judge server with GitHub")
    p.add_argument("--device", action="store_true", help="sign in with a code instead of a browser redirect (SSH, no browser)")
    p.add_argument("--server", help="server URL (default: $JUDGE_SERVER or https://judge.imloul.com)")
    p.set_defaults(fn=cmd_login)
