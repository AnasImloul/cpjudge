import random
import sys

mode, seed = sys.argv[1], int(sys.argv[2])
rng = random.Random(seed)


def emit(rows):
    print(len(rows), len(rows[0]))
    print("\n".join(rows))


def noise(n, m, p):
    return ["".join("#" if rng.random() < p else "." for _ in range(m)) for _ in range(n)]


def snake(n, m):
    rows = []
    for r in range(n):
        if r % 2 == 0:
            rows.append("#" * m)
        else:
            gap = m - 1 if r % 4 == 1 else 0
            rows.append("".join("#" if c == gap else "." for c in range(m)))
    return rows


if mode == "small":
    n, m = rng.randint(1, 6), rng.randint(1, 6)
    emit(noise(n, m, rng.choice([0.0, 0.3, 0.5, 0.7, 1.0])))
else:
    N = 500
    shape = seed % 6
    if shape == 0:
        emit(snake(N, N))
    elif shape == 1:
        emit(["".join("#" if (r + c) % 2 == 0 else "." for c in range(N)) for r in range(N)])
    elif shape == 2:
        emit(["#" * N for _ in range(N)])
    elif shape == 3:
        emit(noise(N, N, 0.59))
    elif shape == 4:
        emit(noise(N, N, 0.5))
    else:
        emit([("#" * N) if c else ("." * N) for c in [1] + [0] * (N - 1)])
