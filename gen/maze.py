import random
from collections import deque
def gen(w, h, seed):
    rng = random.Random(seed)
    op = [[set() for _ in range(w)] for _ in range(h)]
    D = {'N':(0,-1),'S':(0,1),'E':(1,0),'W':(-1,0)}; OPP = {'N':'S','S':'N','E':'W','W':'E'}
    seen = [[False]*w for _ in range(h)]; st = [(0,0)]; seen[0][0] = True
    while st:
        x, y = st[-1]
        nb = [(d,x+dx,y+dy) for d,(dx,dy) in D.items() if 0<=x+dx<w and 0<=y+dy<h and not seen[y+dy][x+dx]]
        if not nb: st.pop(); continue
        d, nx, ny = rng.choice(nb); op[y][x].add(d); op[ny][nx].add(OPP[d]); seen[ny][nx] = True; st.append((nx,ny))
    prev = {(0,0): None}; q = deque([(0,0)])
    while q:
        x, y = q.popleft()
        for d in op[y][x]:
            dx, dy = D[d]; n = (x+dx, y+dy)
            if n not in prev: prev[n] = (x,y); q.append(n)
    p = []; n = (w-1, h-1)
    while n: p.append(n); n = prev[n]
    return [["".join(sorted(c)) for c in row] for row in op], p[::-1]

def good(w, h, seed):
    g, p = gen(w, h, seed)
    return (g, p) if len(p) >= 0.30*w*h else None
