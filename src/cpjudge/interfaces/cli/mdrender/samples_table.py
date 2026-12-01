def render_samples_table(samples, width):
    """Codeforces-style table: one row per example, Input and Output columns."""
    cw = max(10, (width - 7) // 2)
    cells = []
    for inp, exp in samples:
        a, b = inp.rstrip("\n").split("\n"), exp.rstrip("\n").split("\n")
        a = [x if len(x) <= cw else x[:cw - 1] + "…" for x in a]
        b = [x if len(x) <= cw else x[:cw - 1] + "…" for x in b]
        cells.append((a, b))
    w1 = max([len(x) for a, _ in cells for x in a] + [5])
    w2 = max([len(x) for _, b in cells for x in b] + [6])
    d = lambda t: "\033[2m" + t + "\033[0m"
    out = [d("┌─" + "─" * w1 + "─┬─" + "─" * w2 + "─┐"),
           d("│ ") + "\033[1mInput" + " " * (w1 - 5) + "\033[0m" + d(" │ ")
           + "\033[1mOutput" + " " * (w2 - 6) + "\033[0m" + d(" │")]
    for a, b in cells:
        out.append(d("├─" + "─" * w1 + "─┼─" + "─" * w2 + "─┤"))
        for k in range(max(len(a), len(b))):
            x = a[k] if k < len(a) else ""
            y = b[k] if k < len(b) else ""
            out.append(d("│ ") + "\033[97m" + x.ljust(w1) + "\033[0m" + d(" │ ")
                       + "\033[97m" + y.ljust(w2) + "\033[0m" + d(" │"))
    out.append(d("└─" + "─" * w1 + "─┴─" + "─" * w2 + "─┘"))
    return out
