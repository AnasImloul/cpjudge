from .....infra.storage.solutions import find_solution
from ...term import dim


def pick_solution(pdir, arg):
    """The solution to judge: `arg`, else the newest solution.* (noting the choice if there are several)."""
    sol, others = find_solution(pdir, arg)
    if others:
        print(dim(f"(using most recently edited: {sol.name})"))
    return sol
