"""CLI commands. Each module exposes register(subparsers); MODULES sets the order in `judge help`."""
from .account import login, session, sync
from .author import build, calibrate, check, new, publish, stress
from .browse import langs, listing, show, solution
from .solve import imports, judge, mytests, run, timer, web, workspace

MODULES = (judge, timer, run, mytests, workspace, web, show, solution, listing, langs, imports,
           stress, new, build, calibrate, check, publish, login, session, sync)
