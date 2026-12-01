import re
import sys


def fail(msg):
    print(msg)
    sys.exit(1)


data = sys.stdin.read()
if not data.endswith("\n"):
    fail("input must end with a newline")
lines = data[:-1].split("\n")
head = re.fullmatch(r"([1-9][0-9]*) ([1-9][0-9]*)", lines[0])
if not head:
    fail(f"first line must be 'n m': {lines[0]!r}")
n, m = int(head[1]), int(head[2])
if n > 500 or m > 500:
    fail(f"n = {n}, m = {m}: both must be at most 500")
if len(lines) != n + 1:
    fail(f"expected {n} grid rows, got {len(lines) - 1}")
for i, row in enumerate(lines[1:], 1):
    if not re.fullmatch(r"[#.]{%d}" % m, row):
        fail(f"row {i}: must be exactly {m} characters from '#.'")
