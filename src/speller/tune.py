"""Find slip costs on the first test file, then measure once on the second."""
import json
import os
from pathlib import Path

from .checker import Speller
from .distance import distance

DATA = Path(os.environ.get("DATA_DIR", "data"))


def read_tests(name):
    """Lines look like "contented: contenpted contende contended"."""
    out = []
    for line in (DATA / name).read_text().splitlines():
        right, _, wrongs = line.partition(":")
        out += [(right.strip().lower(), w.lower()) for w in wrongs.split()]
    return out


def main():
    speller = Speller((DATA / "big.txt").read_text(encoding="utf-8", errors="ignore"))
    dev, test = read_tests("spell1.txt"), read_tests("spell2.txt")
    options = {w: speller.candidates(w) for _, w in dev + test}
    speller.candidates = lambda w: options[w]  # the candidates never change, so find them once

    def right(pairs, costs, strict):
        return sum(speller.correct(w, costs, strict) == r for r, w in pairs) / len(pairs)

    costs = {k: 1.0 for k in ("insert", "delete", "replace", "swap", "double", "vowel", "key")} | {"first": 0.0}
    strict = max((2.0, 4.0, 6.0, 8.0, 10.0), key=lambda s: right(dev, costs, s))
    best = start = right(dev, costs, strict)
    for _ in range(2):  # change one cost at a time and keep it if it helps
        for k in costs:
            for v in (0.0, 0.5, 1.0) if k == "first" else (0.5, 0.7, 0.85, 1.0, 1.2, 1.5):
                trial = {**costs, k: v}
                if (score := right(dev, trial, strict)) > best:
                    best, costs = score, trial
        for s in (3.0, 4.0, 5.0, 6.0, 7.0, 8.0):
            if (score := right(dev, costs, s)) > best:
                best, strict = score, s
    same = {k: 1.0 for k in costs} | {"first": 0.0}
    known = [r for r, _ in test if r in speller.counts]
    reach = [r for r, w in test if r in {c for c, _ in options[w]}]
    report = {
        "words_in_dictionary": len(speller.counts), "costs": costs, "strictness": strict,
        "first_file": {"typos": len(dev), "simple": round(sum(speller.simple(w) == r for r, w in dev) / len(dev), 4),
                       "all_slips_equal": round(start, 4), "tuned": round(best, 4)},
        "second_file": {"typos": len(test), "simple": round(sum(speller.simple(w) == r for r, w in test) / len(test), 4),
                        "all_slips_equal": round(right(test, same, strict), 4), "tuned": round(right(test, costs, strict), 4),
                        "answer_in_dictionary": round(len(known) / len(test), 4), "answer_within_two_slips": round(len(reach) / len(test), 4),
                        "in_top_3": round(sum(r in [x for x, _ in speller.rank(w, costs, strict)[:3]] or speller.correct(w, costs, strict) == r
                                              for r, w in test) / len(test), 4)}}
    Path("results").mkdir(exist_ok=True)
    Path("results/metrics.json").write_text(json.dumps(report, indent=2))
    print(json.dumps(report, indent=2))
    wrong = [(w, speller.correct(w, costs, strict), r) for r, w in test if speller.correct(w, costs, strict) != r]
    print([(w, g, r, "not in dictionary" if r not in speller.counts else distance(w, r)) for w, g, r in wrong[:30]])


if __name__ == "__main__":
    main()
