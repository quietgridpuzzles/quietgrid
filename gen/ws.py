"""Word search generator (adapted from the Quiet Grid book generator)."""
import random, re

DIR_EASY = [(1, 0), (0, 1), (1, 1)]
DIR_ALL = DIR_EASY + [(-1, 0), (0, -1), (-1, -1), (1, -1), (-1, 1)]
BAD = {"SEX","ASS","FUCK","SHIT","DAMN","HELL","PISS","CUNT","DICK","COCK","TIT","FAG","NAZI","KILL","DIE","GOD","POO","CRAP","BUM","NIG","SLUT","WHORE","RAPE","FART"}

def load_themes(path):
    T = {}
    for line in open(path):
        if ":" not in line: continue
        name, words = line.split(":", 1)
        ws = list(dict.fromkeys(w.strip().upper() for w in words.split()))
        assert all(re.fullmatch(r"[A-Z]+", w) for w in ws), (name, ws)
        T[name.strip()] = ws
    return T

def _count(g, w, N):
    c = 0
    for y in range(N):
        for x in range(N):
            for dx, dy in DIR_ALL:
                ex, ey = x + dx*(len(w)-1), y + dy*(len(w)-1)
                if 0 <= ex < N and 0 <= ey < N and all(g[y+dy*i][x+dx*i] == w[i] for i in range(len(w))): c += 1
    return c // 2 if w == w[::-1] else c

def clean_words(words, N, maxw):
    ws = [w for w in words if len(w) <= N]
    ws = [w for w in ws if not any(w != v and (w in v or w[::-1] in v) for v in ws)]
    return ws[:maxw]

def make(words, dirs, rng, N=14):
    for attempt in range(300):
        g = [[None]*N for _ in range(N)]; place = {}; ok = True
        for w in sorted(words, key=len, reverse=True):
            opts = []
            for y in range(N):
                for x in range(N):
                    for dx, dy in dirs:
                        ex, ey = x + dx*(len(w)-1), y + dy*(len(w)-1)
                        if not (0 <= ex < N and 0 <= ey < N): continue
                        ov = 0; good = True
                        for i, ch in enumerate(w):
                            c = g[y+dy*i][x+dx*i]
                            if c is None: continue
                            if c != ch: good = False; break
                            ov += 1
                        if good and ov < len(w): opts.append((ov, x, y, dx, dy))
            if not opts: ok = False; break
            rng.shuffle(opts); opts.sort(key=lambda o: -o[0])
            o = opts[0] if rng.random() < 0.5 else rng.choice(opts)
            _, x, y, dx, dy = o
            for i, ch in enumerate(w): g[y+dy*i][x+dx*i] = ch
            place[w] = (x, y, dx, dy)
        if not ok: continue
        letters = "".join(words)
        for yy in range(N):
            for xx in range(N):
                if g[yy][xx] is None: g[yy][xx] = rng.choice(letters)
        if all(_count(g, w, N) == 1 for w in words) and not any(
                _count(g, b, N) for b in BAD if not any(b in w or b in w[::-1] for w in words)):
            return ["".join(r) for r in g], {k: list(v) for k, v in place.items()}
    return None
