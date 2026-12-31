import random

import pytest

from speller.checker import Speller, shorten
from speller.distance import distance, explain, neighbours

TEXT = "the the the the then than thank receive receive believe spelling spelling spell their there there there access across actress"


@pytest.fixture(scope="module")
def speller():
    return Speller(TEXT)


@pytest.mark.parametrize("a, b, d", [("kitten", "sitting", 3), ("teh", "the", 1), ("", "abc", 3), ("abc", "abc", 0), ("sunday", "saturday", 3)])
def test_distance(a, b, d):
    assert distance(a, b) == d == distance(b, a)


def test_distance_matches_brute_force():
    """Compare with a slow version that tries everything."""
    from functools import lru_cache

    def slow(a, b):
        @lru_cache(None)
        def f(i, j):
            if not i or not j:
                return i + j
            best = min(f(i - 1, j) + 1, f(i, j - 1) + 1, f(i - 1, j - 1) + (a[i - 1] != b[j - 1]))
            return min(best, f(i - 2, j - 2) + 1) if i > 1 and j > 1 and a[i - 1] == b[j - 2] and a[i - 2] == b[j - 1] else best
        return f(len(a), len(b))

    rng = random.Random(0)
    for _ in range(300):
        a, b = ("".join(rng.choices("abc", k=rng.randint(0, 6))) for _ in range(2))
        assert distance(a, b) == slow(a, b)


def test_explain():
    assert explain("speling", "spelling") in (["add l"],) and explain("teh", "the") == ["swap eh"]
    assert explain("cat", "cut") == ["change a to u"]


def test_costs_change_the_answer():
    assert distance("cat", "cut", {"vowel": 0.5}) == 0.5
    assert distance("speling", "spelling", {"double": 0.25}) == 0.25


def test_keyboard():
    assert neighbours("a", "s") and neighbours("a", "q") and not neighbours("a", "p") and not neighbours("a", "'")


def test_candidates_match_a_full_scan(speller):
    for typed in ("thn", "recieve", "acress", "spel"):
        full = {w for w in speller.counts if distance(typed, w) <= 2}
        assert {w for w, _ in speller.candidates(typed)} == full


def test_corrections(speller):
    assert speller.correct("Teh") == "the" and speller.correct("speling") == "spelling" and speller.correct("recieve") == "receive"
    assert speller.correct("the") == "the" and speller.correct("zzzzzz") == "zzzzzz"


def test_default_costs_match_the_saved_results():
    import json
    from pathlib import Path

    from speller.checker import COSTS, STRICTNESS
    saved = json.loads((Path(__file__).parents[1] / "results" / "metrics.json").read_text())
    assert saved["costs"] == COSTS and saved["strictness"] == STRICTNESS


def test_shorten():
    assert shorten("ab", 1) == {"ab", "a", "b"}
