import re
import sys


def fail(msg):
    print(msg)
    sys.exit(1)


data = sys.stdin.read()
if not data.endswith("\n"):
    fail("input must end with a newline")
lines = data[:-1].split("\n")
if not re.fullmatch(r"[1-9][0-9]*", lines[0]):
    fail(f"t: not a positive integer: {lines[0]!r}")
t = int(lines[0])
if t > 10**4:
    fail(f"t = {t} > 10^4")
if len(lines) != t + 1:
    fail(f"expected {t} strings, got {len(lines) - 1} lines")
total = 0
for i, s in enumerate(lines[1:], 1):
    if not re.fullmatch(r"[()\[\]{}]{1,200000}", s):
        fail(f"case {i}: must be 1 to 2*10^5 characters from ()[]{{}}")
    total += len(s)
if total > 2 * 10**5:
    fail(f"total length {total} > 2*10^5")
