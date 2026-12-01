import re
import sys

INT = re.compile(r"-?(0|[1-9][0-9]*)")


def fail(msg):
    print(msg)
    sys.exit(1)


def integer(tok, lo, hi, what):
    if not INT.fullmatch(tok) or tok == "-0":
        fail(f"{what}: not an integer: {tok!r}")
    v = int(tok)
    if not lo <= v <= hi:
        fail(f"{what} = {v} out of range [{lo}, {hi}]")
    return v


data = sys.stdin.read()
if not data.endswith("\n"):
    fail("input must end with a newline")
lines = data[:-1].split("\n")
if len(lines) != 3:
    fail(f"expected 3 lines, got {len(lines)}")
n = integer(lines[0], 1, 2 * 10**5, "n")
toks = lines[1].split(" ")
if len(toks) != n:
    fail(f"expected {n} numbers on line 2, got {len(toks)}")
for t in toks:
    integer(t, -10**9, 10**9, "nums[i]")
integer(lines[2], -2 * 10**9, 2 * 10**9, "k")
