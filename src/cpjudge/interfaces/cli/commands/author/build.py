from .....authoring.build.tests import build_tests
from .....authoring.calibrate.limits import calibrate
from .....infra.langs.registry import load_langs
from .....infra.storage.meta import read_meta
from .....core.errors import JudgeError
from .....infra.storage.paths import find_problem
from .....infra.storage.sealed import is_sealed
from .....judging.cases.reference import compile_ref
from ...term import green, yellow
from .calibrate import print_calibration


def cmd_build(args):
    pdir = find_problem()
    if is_sealed(pdir):
        raise JudgeError("this problem is sealed; building needs the plaintext .judge/ folder")
    meta = read_meta(pdir)
    langs = load_langs()
    ref = compile_ref(pdir, langs)
    for ev in build_tests(pdir, meta, langs, ref):
        if ev["type"] == "warn":
            print(yellow(f"warning: {ev['msg']}"))
        elif ev["type"] == "load":
            print(f"  load {ev['name']}: {ev['bytes'] / 1e6:6.2f} MB in, ref {ev['ref_time']:.3f}s")
        else:
            built = ev
    print(green(f"built {built['samples']} samples, {built['manual']} manual + {built['random']} random "
                f"correctness tests, {built['load']} load tests (all inputs validated)"))
    if not args.no_calibrate and built["load"]:
        print_calibration(calibrate(pdir, meta, langs, ref))
    return 0


def register(sub):
    p = sub.add_parser("build", help="[author] generate tests + expected outputs, then calibrate")
    p.add_argument("--no-calibrate", action="store_true")
    p.set_defaults(fn=cmd_build)
