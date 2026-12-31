# Code map: Spelling Correction Using Edit Distance

Every file, class, method and function in this project: what it does, and why it is there.

![Code map](code-map.png)


## Files

| File | What it is for | Uses |
|---|---|---|
| [distance.py](../src/speller/distance.py) | Measures how many typing slips separate two words. | nothing else here |
| [checker.py](../src/speller/checker.py) | Picks the word the person most likely meant. | [distance.py](#distancepy) |
| [tune.py](../src/speller/tune.py) | Learns the cost of each kind of slip. | [checker.py](#checkerpy), [distance.py](#distancepy) |
| [plots.py](../src/speller/plots.py) | Draws the distance table and the results. | [distance.py](#distancepy) |
| [download.py](../download.py) | Fetches the public data this project uses. | nothing else here |

## distance.py

Measures how many typing slips separate two words.

`table` does all the work. It goes through the cells row by row and collects the possible moves for each of them in the list `options`. The cheapest move is stored in `d`, and its name in `step`. `distance` only reads the last number, and `explain` follows the names backwards.

With `costs=None`, every slip costs 1. That is the classic edit distance, which the simple baseline uses.

| Name | What it does | Why it is there | Used by |
|---|---|---|---|
| [`neighbours()`](../src/speller/distance.py#L8) | Says whether two letters are next to each other on a keyboard<br>*Takes* `a`, `b` | Hitting the key next door is a likely slip | `table` |
| [`table()`](../src/speller/distance.py#L16) | Fills in the distance table, one cell at a time<br>*Takes* `wrong`, `right`, `costs=None` | The core of the project: each cell only needs the finished cells beside it | `distance`, `draw_table` in plots.py, `explain` |
| [`distance()`](../src/speller/distance.py#L51) | Returns the bottom-right cell of the table<br>*Takes* `wrong`, `right`, `costs=None` | The cheapest way to turn one word into the other | `Speller.candidates` in checker.py, `Speller.rank` in checker.py, `main` in tune.py |
| [`explain()`](../src/speller/distance.py#L55) | Walks back through the table and lists the slips in words<br>*Takes* `wrong`, `right` | Shows what the person probably did wrong | the tests, or you |

## checker.py

Picks the word the person most likely meant.

A `Speller` is built from any pile of text. Counting its words gives the dictionary and tells how common each word is, so no other data is needed.

`rank` gives the full list with scores, and `correct` returns only the winner. A word that is already in the dictionary is never changed, which is why real-word mistakes are not found.

| Name | What it does | Why it is there | Used by |
|---|---|---|---|
| [`words()`](../src/speller/checker.py#L18) | Splits text into lower-case words<br>*Takes* `text` | Used to build the dictionary from a large text | `Speller.__init__` |
| [`shorten()`](../src/speller/checker.py#L22) | Lists every version of a word with up to two letters removed<br>*Takes* `word`, `most` | Two similar words share a shortened form, which makes looking them up fast | `Speller.__init__`, `Speller.candidates` |
| [`class Speller`](../src/speller/checker.py#L28) | Holds the word counts and the fast lookup table | Everything needed to correct a word | `main` in tune.py |
| [`.__init__()`](../src/speller/checker.py#L29) | Counts the words and stores their shortened forms<br>*Takes* `text`, `reach=2` | Done once, so that each correction is quick | runs when you create one |
| [`.candidates()`](../src/speller/checker.py#L39) | Finds every known word within two slips<br>*Takes* `typed` | Only these need a proper score | `.simple()`, `.rank()`, `main` in tune.py |
| [`.simple()`](../src/speller/checker.py#L43) | Picks the most common word at the smallest distance<br>*Takes* `typed` | The baseline to beat | `main` in tune.py |
| [`.rank()`](../src/speller/checker.py#L50) | Scores each candidate by how common it is and how likely the slip is<br>*Takes* `typed`, `costs=COSTS`, `strictness=STRICTNESS` | This is the noisy-channel model | `.correct()`, `main` in tune.py |
| [`.correct()`](../src/speller/checker.py#L61) | Returns the best candidate, or the word itself if it is known<br>*Takes* `typed`, `costs=COSTS`, `strictness=STRICTNESS` | The function you normally use | `main` in tune.py |

## tune.py

Learns the cost of each kind of slip.

The first file of typos is used for learning and the second one only for the final score. Finding candidates is the slow part, so it is done once for every typo and then reused for each set of costs.

| Name | What it does | Why it is there | Used by |
|---|---|---|---|
| [`read_tests()`](../src/speller/tune.py#L12) | Reads pairs of right and wrong spellings<br>*Takes* `name` | The data to learn from and to test on | `main` |
| [`main()`](../src/speller/tune.py#L21) | Tries different costs on one file and scores them once on another | Produces the costs in checker.py and the numbers in the README | you, from the command line |

## plots.py

Draws the distance table and the results.

`draw_table` calls the same `table` function as the checker, so the picture always shows what the code really does.

| Name | What it does | Why it is there | Used by |
|---|---|---|---|
| [`draw_table()`](../src/speller/plots.py#L16) | Draws the table for one typo and highlights the best route<br>*Takes* `wrong`, `right`, `path` | Makes the algorithm visible | `main` |
| [`main()`](../src/speller/plots.py#L38) | Draws the table and the results chart | Produces the pictures in the README | you, from the command line |

## download.py

Fetches the public data this project uses.

Each entry in `FILES` holds an address and a size limit in megabytes. A file that is already there is skipped. If a download turns out larger than its limit, the program stops, because then something other than the expected file is arriving.

| Name | What it does | Why it is there | Used by |
|---|---|---|---|
| [`main()`](../download.py#L14) | Downloads each file once, and stops if a file is larger than expected | The data belongs to others, so it is fetched from them and not stored here | you, from the command line |

## Tests

Each test checks one promise that the code makes.

**[test_speller.py](../tests/test_speller.py)**

- Distance
- Distance matches brute force
- Explain
- Costs change the answer
- Keyboard
- Candidates match a full scan
- Corrections
- Default costs match the saved results
- Shorten
