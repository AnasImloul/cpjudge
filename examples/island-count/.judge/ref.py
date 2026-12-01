class Solution:
    def islandCount(self, grid: list[str]) -> int:
        n, m = len(grid), len(grid[0])
        land = [c == "#" for row in grid for c in row]
        islands = 0
        for start in range(n * m):
            if not land[start]:
                continue
            islands += 1
            land[start] = False
            stack = [start]
            while stack:
                cell = stack.pop()
                r, c = divmod(cell, m)
                for nr, nc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
                    if 0 <= nr < n and 0 <= nc < m and land[nr * m + nc]:
                        land[nr * m + nc] = False
                        stack.append(nr * m + nc)
        return islands
