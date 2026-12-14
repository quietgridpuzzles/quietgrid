"""Nonogram (picross / griddler) tools: clues, a line-by-line logical solver and a generator.
A puzzle is accepted only if line logic alone solves it, which also proves the solution is unique."""
import random
from functools import lru_cache

def clues_of(line):
    out, run = [], 0
    for v in line:
        if v: run += 1
        elif run: out.append(run); run = 0
    if run: out.append(run)
    return out or [0]

def solve_line(clue, cells):
    """cells: list of -1/0/1. Returns new list with every forced cell set, or None if contradiction."""
    n = len(cells); blocks = [b for b in clue if b > 0]; m = len(blocks)
    canfill = [False]*n; canempty = [False]*n
    @lru_cache(None)
    def ok(i, j):  # can blocks j.. be placed in cells i.. ?
        if j == m: return all(cells[k] != 1 for k in range(i, n))
        b = blocks[j]
        if i + b > n: return False
        res = False
        if cells[i] != 1 and ok(i + 1, j): res = True
        if not res and all(cells[k] != 0 for k in range(i, i + b)) and (i + b == n or cells[i + b] != 1) and ok(min(n, i + b + 1), j + 1):
            res = True
        return res
    if not ok(0, 0): return None
    # forward walk marking possibilities
    seen = set()
    def walk(i, j):
        if (i, j) in seen: return
        seen.add((i, j))
        if j == m:
            for k in range(i, n): canempty[k] = True
            return
        b = blocks[j]
        if i + b > n: return
        if cells[i] != 1 and ok(i + 1, j):
            canempty[i] = True; walk(i + 1, j)
        if all(cells[k] != 0 for k in range(i, i + b)) and (i + b == n or cells[i + b] != 1) and ok(min(n, i + b + 1), j + 1):
            for k in range(i, i + b): canfill[k] = True
            if i + b < n: canempty[i + b] = True
            walk(min(n, i + b + 1), j + 1)
    walk(0, 0)
    out = []
    for k in range(n):
        if canfill[k] and not canempty[k]: out.append(1)
        elif canempty[k] and not canfill[k]: out.append(0)
        else: out.append(cells[k])
    return out

def solve(rows, cols, trace=False):
    h, w = len(rows), len(cols)
    g = [[-1]*w for _ in range(h)]
    steps = []; changed = True; passes = 0
    while changed:
        changed = False; passes += 1
        for r in range(h):
            new = solve_line(tuple(rows[r]), g[r])
            if new is None: return None, passes, steps
            if new != g[r]:
                if trace: steps.append(("row", r, g[r][:], new[:]))
                g[r] = new; changed = True
        for c in range(w):
            col = [g[r][c] for r in range(h)]
            new = solve_line(tuple(cols[c]), col)
            if new is None: return None, passes, steps
            if new != col:
                if trace: steps.append(("col", c, col, new[:]))
                for r in range(h): g[r][c] = new[r]
                changed = True
    solved = all(v != -1 for row in g for v in row)
    return (g if solved else None), passes, steps

def from_grid(grid):
    rows = [clues_of(r) for r in grid]
    cols = [clues_of([grid[r][c] for r in range(len(grid))]) for c in range(len(grid[0]))]
    return rows, cols

def random_puzzle(w, h, rng, density=0.58, min_passes=3):
    while True:
        grid = [[1 if rng.random() < density else 0 for _ in range(w)] for _ in range(h)]
        rows, cols = from_grid(grid)
        sol, passes, _ = solve(rows, cols)
        if sol is not None and passes >= min_passes:
            return dict(w=w, h=h, rows=rows, cols=cols, grid=grid, passes=passes)

def picture(name, art):
    grid = [[1 if ch == "#" else 0 for ch in line] for line in art.strip("\n").split("\n")]
    assert len({len(r) for r in grid}) == 1, name
    rows, cols = from_grid(grid)
    sol, passes, _ = solve(rows, cols)
    return dict(name=name, w=len(grid[0]), h=len(grid), rows=rows, cols=cols, grid=grid, passes=passes, unique=sol is not None)
