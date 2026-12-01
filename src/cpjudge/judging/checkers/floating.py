from .text import show_line


def make_float_checker(eps):
    def check(inp, exp, got):
        e, g = exp.split(), got.split()
        if len(e) != len(g):
            return False, f"expected {len(e)} tokens, got {len(g)}"
        for i, (a, b) in enumerate(zip(e, g)):
            if a == b:
                continue
            try:
                x, y = float(a), float(b)
            except ValueError:
                return False, f"token {i + 1}: expected {show_line(a)}, got {show_line(b)}"
            if abs(x - y) > eps * max(1.0, abs(x)):
                return False, f"token {i + 1}: expected {a}, got {b} (tolerance {eps})"
        return True, ""
    return check
