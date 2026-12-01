"""JSON API for the web UI. Each route is fn(ctx, params) -> dict or Stream."""
from . import account, cloud, judge, mytests, problem, problems, reference, run, solution, timer
from .stream import Stream

ROUTES = {
    ("GET", "/api/problems"): problems.listing,
    ("GET", "/api/state"): problem.state,
    ("GET", "/api/poll"): problem.poll,
    ("GET", "/api/solution"): solution.load,
    ("POST", "/api/solution"): solution.save,
    ("POST", "/api/solution/open"): solution.open_lang,
    ("GET", "/api/starter"): solution.starter_code,
    ("GET", "/api/reference"): reference.load,
    ("POST", "/api/run"): run.run_inputs,
    ("POST", "/api/judge"): judge.judge,
    ("POST", "/api/mytests"): mytests.add,
    ("POST", "/api/mytests/delete"): mytests.delete,
    ("POST", "/api/timer"): timer.act,
    ("POST", "/api/sync"): cloud.sync_now,
    ("POST", "/api/sync/resolve"): cloud.settle,
    ("GET", "/api/account"): account.status,
    ("POST", "/api/account/login"): account.login,
    ("POST", "/api/account/logout"): account.logout_,
}

__all__ = ["ROUTES", "Stream"]
