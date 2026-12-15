"""Cryptograms: simple substitution ciphers of proverbs and public-domain quotations."""
import random, string

EASY = [
 ("A stitch in time saves nine.", "Proverb"), ("Actions speak louder than words.", "Proverb"),
 ("All that glitters is not gold.", "Proverb"), ("Every cloud has a silver lining.", "Proverb"),
 ("Fortune favours the bold.", "Proverb"), ("Honesty is the best policy.", "Proverb"),
 ("Look before you leap.", "Proverb"), ("Many hands make light work.", "Proverb"),
 ("Necessity is the mother of invention.", "Proverb"), ("Rome was not built in a day.", "Proverb"),
 ("The early bird catches the worm.", "Proverb"), ("Too many cooks spoil the broth.", "Proverb"),
]
HARD = [
 ("It is a truth universally acknowledged, that a single man in possession of a good fortune, must be in want of a wife.", "Jane Austen, Pride and Prejudice"),
 ("All the world's a stage, and all the men and women merely players.", "William Shakespeare, As You Like It"),
 ("It was the best of times, it was the worst of times.", "Charles Dickens, A Tale of Two Cities"),
 ("The course of true love never did run smooth.", "William Shakespeare, A Midsummer Night's Dream"),
 ("Happy families are all alike; every unhappy family is unhappy in its own way.", "Leo Tolstoy, Anna Karenina (tr. Constance Garnett)"),
 ("There is nothing either good or bad, but thinking makes it so.", "William Shakespeare, Hamlet"),
 ("Hope is the thing with feathers that perches in the soul.", "Emily Dickinson"),
 ("Early to bed and early to rise, makes a man healthy, wealthy, and wise.", "Benjamin Franklin"),
 ("A journey of a thousand miles begins with a single step.", "Chinese proverb, attributed to Laozi"),
 ("Brevity is the soul of wit.", "William Shakespeare, Hamlet"),
]

def cipher(rng):
    a = list(string.ascii_uppercase)
    while True:
        b = a[:]; rng.shuffle(b)
        if all(x != y for x, y in zip(a, b)): return dict(zip(a, b))

def make(text, source, rng, hints=0):
    key = cipher(rng)
    plain = text.upper()
    enc = "".join(key.get(ch, ch) for ch in plain)
    letters = sorted({ch for ch in plain if ch.isalpha()}, key=lambda c: -plain.count(c))
    # hints: reveal letters that are common but not the most common (keeps some challenge)
    hint = sorted(rng.sample(letters[2:10], hints)) if hints else []
    return dict(text=text, plain=plain, enc=enc, source=source, hints={key[h]: h for h in hint})
