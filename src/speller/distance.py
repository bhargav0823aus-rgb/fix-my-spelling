"""How far apart are two words? Count the typing slips needed to turn one into the other."""

ROWS = ["qwertyuiop", "asdfghjkl", "zxcvbnm"]
SPOT = {c: (r, i + 0.5 * r) for r, row in enumerate(ROWS) for i, c in enumerate(row)}
VOWELS = set("aeiouy")


def neighbours(a, b):
    """Are these two letters next to each other on a keyboard?"""
    if a not in SPOT or b not in SPOT:
        return False
    (r1, c1), (r2, c2) = SPOT[a], SPOT[b]
    return abs(r1 - r2) <= 1 and abs(c1 - c2) <= 1


def table(wrong, right, costs=None):
    """Fill the distance table one cell at a time. Each cell uses only its finished neighbours.

    cell[i][j] = cheapest way to turn the first i letters of `wrong` into the first j letters of `right`.
    With costs=None, every slip costs 1.
    """
    c = {"insert": 1, "delete": 1, "replace": 1, "swap": 1, "double": 1, "vowel": 1, "key": 1, "first": 0, **(costs or {})}
    m, n = len(wrong), len(right)
    d = [[0.0] * (n + 1) for _ in range(m + 1)]
    step = [[""] * (n + 1) for _ in range(m + 1)]
    for i in range(m + 1):
        for j in range(n + 1):
            if i == j == 0:
                continue
            options = []
            early = c["first"] if min(i, j) <= 1 else 0  # people rarely get the first letter wrong
            if i:
                extra = c["double"] if i > 1 and wrong[i - 1] == wrong[i - 2] else c["delete"]
                options.append((d[i - 1][j] + extra + early, "delete"))
            if j:
                missing = c["double"] if j > 1 and right[j - 1] == right[j - 2] else c["insert"]
                options.append((d[i][j - 1] + missing + early, "insert"))
            if i and j:
                a, b = wrong[i - 1], right[j - 1]
                if a == b:
                    options.append((d[i - 1][j - 1], "keep"))
                else:
                    cost = c["vowel"] if a in VOWELS and b in VOWELS else c["key"] if neighbours(a, b) else c["replace"]
                    options.append((d[i - 1][j - 1] + cost + early, "replace"))
                if i > 1 and j > 1 and a == right[j - 2] and wrong[i - 2] == b:
                    options.append((d[i - 2][j - 2] + c["swap"], "swap"))
            d[i][j], step[i][j] = min(options)
    return d, step


def distance(wrong, right, costs=None):
    return table(wrong, right, costs)[0][-1][-1]


def explain(wrong, right):
    """The list of slips, read back from the end of the table to the start."""
    _, step = table(wrong, right)
    i, j, out = len(wrong), len(right), []
    while i or j:
        s = step[i][j]
        if s == "delete":
            out.append(f"remove {wrong[i - 1]}")
        elif s == "insert":
            out.append(f"add {right[j - 1]}")
        elif s == "replace":
            out.append(f"change {wrong[i - 1]} to {right[j - 1]}")
        elif s == "swap":
            out.append(f"swap {wrong[i - 2]}{wrong[i - 1]}")
        i -= {"insert": 0, "swap": 2}.get(s, 1)
        j -= {"delete": 0, "swap": 2}.get(s, 1)
    return out[::-1]
