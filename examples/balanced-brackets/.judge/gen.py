import random
import sys

mode, seed = sys.argv[1], int(sys.argv[2])
rng = random.Random(seed)
OPEN, CLOSE = "([{", ")]}"


def balanced(n, deep=False):
    out, stack = [], []
    while len(out) + len(stack) < n or stack:
        if stack and (len(out) + len(stack) >= n or (not deep and rng.random() < 0.5)):
            out.append(CLOSE[stack.pop()])
        else:
            k = rng.randrange(3)
            stack.append(k)
            out.append(OPEN[k])
    return "".join(out)


def broken(s):
    if len(s) < 2 or rng.random() < 0.3:
        return s + rng.choice(OPEN + CLOSE)
    i = rng.randrange(len(s))
    return s[:i] + rng.choice([c for c in OPEN + CLOSE if c != s[i]]) + s[i + 1:]


def emit(cases):
    print(len(cases))
    print("\n".join(cases))


if mode == "small":
    cases = []
    for _ in range(rng.randint(1, 6)):
        r = rng.random()
        if r < 0.4:
            cases.append(balanced(2 * rng.randint(1, 5)))
        elif r < 0.8:
            cases.append(broken(balanced(2 * rng.randint(1, 4))))
        else:
            cases.append("".join(rng.choice(OPEN + CLOSE) for _ in range(rng.randint(1, 8))))
    emit(cases)
else:
    shape = seed % 6
    N = 2 * 10**5
    if shape == 0:
        emit([balanced(N, deep=True)])
    elif shape == 1:
        emit([broken(balanced(N - 2, deep=True)) if rng.random() < 0.5 else balanced(N - 2, deep=True)[:-1] + "]"])
    elif shape == 2:
        emit([balanced(20) if rng.random() < 0.5 else broken(balanced(18)) for _ in range(10**4)])
    elif shape == 3:
        emit(["(" * (N // 2) + ")" * (N // 2 - 1) + "]"])
    elif shape == 4:
        emit([balanced(N)])
    else:
        emit([balanced(2000, deep=True) for _ in range(100)])
