import sys

lines = sys.stdin.read().split("\n")
n, m = map(int, lines[0].split())
grid = lines[1:1 + n]
label = {(r, c): r * m + c for r in range(n) for c in range(m) if grid[r][c] == "#"}
changed = True
while changed:
    changed = False
    for (r, c), v in list(label.items()):
        best = min([v] + [label[p] for p in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)) if p in label])
        if best < v:
            label[(r, c)] = best
            changed = True
print(len(set(label.values())))
