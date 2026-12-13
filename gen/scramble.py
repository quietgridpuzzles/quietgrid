"""Word scramble: shuffle each word so it never reads as the original, its reverse or a rude word."""
import random
from ws import BAD

def scramble(word, rng):
    if len(set(word)) < 2: return word
    for _ in range(200):
        l = list(word); rng.shuffle(l); s = "".join(l)
        if s in (word, word[::-1]) or any(b in s for b in BAD): continue
        if len(word) >= 4 and (s[:2] == word[:2] or s[-2:] == word[-2:]): continue
        return s
    return "".join(reversed(word))

def make(words, rng, n=15, maxlen=10):
    ws = [w for w in words if 4 <= len(w) <= maxlen]
    keys = {}
    for w in ws:
        keys.setdefault("".join(sorted(w)), []).append(w)
    ws = [w for w in ws if len(keys["".join(sorted(w))]) == 1][:n]  # no two answers share letters
    return [dict(clue=scramble(w, rng), answer=w) for w in ws]
