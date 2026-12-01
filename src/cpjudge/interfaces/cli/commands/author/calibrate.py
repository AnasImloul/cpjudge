from .....authoring.calibrate.limits import calibrate
from .....infra.langs.registry import load_langs
from .....infra.storage.meta import read_meta
from .....infra.storage.paths import find_problem
from ...term import bold, dim, green, yellow


def print_calibration(events):
    for ev in events:
        kind = ev["type"]
        if kind == "calibrated":
            limit = f"{ev['limit']:.1f}s"
            print(f"calibrated: ref slowest {ev['worst']:.3f}s -> time_limit {bold(limit)} "
                  f"(max({ev['floor']}, {ev['factor']}x ref))")
        elif kind == "brute":
            shown = f">{ev['limit']:.1f}s" if ev["verdict"] == "TLE" else f"{ev['elapsed']:.3f}s"
            print(dim(f"  brute on {ev['name']}: {ev['verdict']} {shown}"))
        elif ev["tle"] == 0:
            print(yellow("warning: brute passes every load test within the limit; "
                         "load tests don't separate complexities. Make them bigger or nastier."))
        else:
            print(green(f"brute TLEs on {ev['tle']}/{ev['total']} load tests (good: slow solutions are rejected)"))


def cmd_calibrate(args):
    pdir = find_problem()
    print_calibration(calibrate(pdir, read_meta(pdir), load_langs()))
    return 0


def register(sub):
    p = sub.add_parser("calibrate", help="[author] time ref on load tests and set time_limit")
    p.set_defaults(fn=cmd_calibrate)
