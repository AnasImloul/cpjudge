import sys


def balanced(s):
    while True:
        t = s.replace("()", "").replace("[]", "").replace("{}", "")
        if t == s:
            return s == ""
        s = t


lines = sys.stdin.read().split("\n")
t = int(lines[0])
print("\n".join("YES" if balanced(lines[1 + i]) else "NO" for i in range(t)))
