"""Pick the word the person most likely meant.

best = argmax  P(word) x P(what was typed | word)
               how common     how likely that slip is
"""
import math
import re
from collections import Counter, defaultdict
from itertools import combinations

from .distance import distance

# Learned from 270 real typos. Run tune.py to repeat the search.
COSTS = {"insert": 0.7, "delete": 1.2, "replace": 1.5, "swap": 1.0, "double": 0.5, "vowel": 1.0, "key": 1.0, "first": 0.0}
STRICTNESS = 7.0


def words(text):
    return re.findall(r"[a-z]+(?:'[a-z]+)?", text.lower())


def shorten(word, most):
    """Every version of the word with up to `most` letters removed."""
    return {"".join(c for i, c in enumerate(word) if i not in gone) for k in range(min(most, len(word)) + 1)
            for gone in combinations(range(len(word)), k)}


class Speller:
    def __init__(self, text, reach=2):
        self.counts = Counter(words(text))
        self.total, self.reach = sum(self.counts.values()), reach
        # Two words within two slips of each other share a shortened form. Looking those up is
        # far faster than comparing the typo with every word.
        self.nearby = defaultdict(list)
        for w in self.counts:
            for s in shorten(w, reach):
                self.nearby[s].append(w)

    def candidates(self, typed):
        found = {w for s in shorten(typed, self.reach) for w in self.nearby.get(s, ())}
        return [(w, d) for w in found if (d := distance(typed, w)) <= self.reach]

    def simple(self, typed):
        """Baseline: the most common word at the smallest distance."""
        if typed in self.counts:
            return typed
        options = self.candidates(typed)
        return min(options, key=lambda r: (r[1], -self.counts[r[0]], r[0]))[0] if options else typed

    def rank(self, typed, costs=COSTS, strictness=STRICTNESS):
        """Score = log P(word) - strictness x cost of the slips. Best first."""
        typed = typed.lower()
        options = [w for w, _ in self.candidates(typed)] + [typed] * (typed not in self.counts)
        scored = []
        for w in options:
            if w not in self.counts:
                continue
            scored.append((math.log(self.counts[w] / self.total) - strictness * distance(typed, w, costs), w))
        return [(w, s) for s, w in sorted(scored, reverse=True)]

    def correct(self, typed, costs=COSTS, strictness=STRICTNESS):
        if typed.lower() in self.counts:
            return typed.lower()
        best = self.rank(typed, costs, strictness)
        return best[0][0] if best else typed.lower()
