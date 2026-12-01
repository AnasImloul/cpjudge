from .....authoring.seal.seal import seal_problem
from .....infra.storage.paths import find_problem
from .....infra.storage.sealed import SEALED
from ...term import dim, green


def cmd_seal(args):
    r = seal_problem(find_problem())
    print(green(f"sealed .judge/ into {SEALED}") + f" ({r['files']} files, {r['bytes'] / 1e6:.1f} MB). "
          "The plaintext .judge/ folder is deleted.")
    print(dim(f"key: {r['store']}. Sealed problems open only on this machine."))
    return 0


def register(sub):
    p = sub.add_parser("seal", help="[author] encrypt .judge/ (ref, tests, ...) into .judge.sealed")
    p.set_defaults(fn=cmd_seal)
