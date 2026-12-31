# Fix My Spelling

When you see *thier*, you know it means *their*. You are quietly combining two facts: *their* is a very common word, and swapping two letters is an easy slip to make.

This spell checker does the same sum. It is called a **noisy channel** model: imagine that the right word was sent down a bad phone line and came out garbled, then work backwards.

![How it works](images/how-it-works.png)

## A worked example

You typed **thier**. The dictionary has 57 words within two slips of it. These are the top four:

| Candidate | Times seen | What went wrong | How common, log P(word) | Cost of the slip × 7 | Total |
|---|---|---|---|---|---|
| **their** | 2,955 | *ei* was swapped | −5.9 | −7.0 | **−12.9** |
| thiers | 13 | missed the *s* | −11.3 | −4.9 | −16.2 |
| thief | 12 | typed *r* for *f* | −11.4 | −7.0 | −18.4 |
| there | 2,875 | two slips | −5.9 | −13.3 | −19.2 |

*There* is just as common as *their*, but needs two slips. *Thiers* (a surname in one of the source books) needs only a cheap slip, but is very rare. *Their* wins on balance.

## How the code works

### 1. Measuring distance with a table

How many slips turn one word into another? [distance.py](src/speller/distance.py) fills in a table one cell at a time, and each cell only needs the finished cells next to it.

![Distance table for thier and their](images/distance-table.png)

Each number is the cheapest way to turn the first letters on the left (what you typed) into the first letters along the top (the real word). The blue cells show the best route: *t* and *h* match for free, *ie* is swapped for a cost of 1, then *r* matches. The answer is in the bottom right corner: **1 slip**.

### 2. Not all slips are equal

Counting every slip as 1 is a rough guess. The costs here were learned from 270 real typos:

| Slip | Example | Learned cost |
|---|---|---|
| Missing or extra double letter | *speling* | 0.5 |
| Leaving a letter out | *goverment* | 0.7 |
| Swapping two letters | *thier* | 1.0 |
| Wrong vowel, or the key next door | *definately* | 1.0 |
| Adding an extra letter | *arguement* | 1.2 |
| Any other wrong letter | | 1.5 |

People leave letters out more often than they add them, so that is the cheaper mistake to assume.

### 3. Finding candidates quickly

Comparing a typo with all 29,904 words is slow. [checker.py](src/speller/checker.py) uses a shortcut: if two words are within two slips of each other, you can delete up to two letters from each and reach the same string.

```python
for w in self.counts:
    for s in shorten(w, reach):
        self.nearby[s].append(w)
```

All the shortened forms are stored once. After that, finding candidates is a few dictionary lookups. A test checks that this finds exactly the same words as the slow way.

## Results

Costs were learned on one file of typos and tested on another.

![Results](results/scores.png)

| Method | 270 typos used for learning | 400 new typos |
|---|---|---|
| Most common word at the smallest distance | 74.8% | 67.5% |
| **Noisy channel with learned costs** | 84.4% | **74.2%** |

- The simple method scores the same as Peter Norvig reports for his well-known short spell checker (75% and 68%), which is a good sign that the basics are right.
- Learning costs fixes 27 more of the 400 new typos.
- The bigger gain on the first file (10 points, against 7) is partly the model fitting that file. **Only the second column is a fair score.**

## Where it goes wrong

- **It cannot suggest a word it has never seen.** For 43 of the 400 typos, the right word is missing from the dictionary, including *adaptable* and *unresolved*. The dictionary comes from a pile of mostly old books. Counting only words that are present and within two slips, the best possible score is 84%.
- **It ignores typos that are real words.** Type *latter* when you mean *later* and it sees nothing wrong. Fixing that needs the words around it.
- **Common words can win unfairly.** *Plesent* becomes *present*, when the person meant *pleasant*.

## Code map

![Every file and function](docs/code-map.png)

Each box is a file. Orange boxes are the ones you run, and arrows show which file uses which. **[Read the full guide](docs/CODE_MAP.md)** for what each of the 17 functions, classes and methods does, why it is there, and what uses it.

## Run it

```bash
pip install -e .[dev]
python -m pytest              # needs no data
python download.py            # 7 MB
python -m speller.tune        # learns the costs, then tests them
python -m speller.plots
```

```python
from speller.checker import Speller

speller = Speller(open("data/big.txt", encoding="utf-8", errors="ignore").read())
speller.correct("speling")    # 'spelling'
```

## Credits

- Peter Norvig, [*How to Write a Spelling Corrector*](https://norvig.com/spell-correct.html), for the text, the test files and the starting idea
- Kernighan, Church and Gale, *A Spelling Correction Program Based on a Noisy Channel Model* (1990)
- The deletion shortcut follows Wolf Garbe's SymSpell
