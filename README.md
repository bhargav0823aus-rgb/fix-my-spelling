# Spelling Correction Using Edit Distance

When you see *thier*, you know it means *their*. You are quietly combining two facts: *their* is a very common word, and swapping two letters is an easy slip to make.

This spell checker does the same sum. It is called a **noisy channel** model: imagine that the right word was sent down a bad phone line and came out garbled, then work backwards.

![How it works](images/how-it-works.png)

## Where this is used

You meet this idea many times a day: when your phone corrects a message, when a search box asks "did you mean...?", and when a scanner turns a photo of a page into text. Speech recognition and translation were built on the same model for decades. In every case, something clean went in, something damaged came out, and the program has to guess the original.

**The idea in one line.** For every possible word, multiply two chances:

`how common is the word?` × `how likely is this slip, if that word was meant?`

This is Bayes' rule. The first part needs only a pile of ordinary text. The second part needs examples of typing mistakes.

**A little history.** In 1964 Frederick Damerau looked at real typing mistakes and found that about 80% were a single slip of four kinds: a letter too many, a letter missing, a wrong letter, or two letters swapped. Those are still the four moves used here. The noisy channel spell checker comes from Bell Labs in 1990. Peter Norvig made it famous in 2007 with a version that fits on one page.

### The words used on this page

| Term | Meaning |
|---|---|
| Edit distance | the smallest number of slips that turns one word into another |
| Candidate | a known word that is close enough to what was typed |
| Noisy channel | the picture of a word that gets damaged on its way |
| log P(word) | the logarithm of how often the word appears. Common words are near −5, rare ones near −12 |

## A worked example

You typed **thier**. The dictionary has 57 words within two slips of it. These are the top four:

| Candidate | Times seen | What went wrong | How common, log P(word) | Cost of the slip × 7 | Total |
|---|---|---|---|---|---|
| **their** | 2,955 | *ei* was swapped | −5.9 | −7.0 | **−12.9** |
| thiers | 13 | missed the *s* | −11.3 | −4.9 | −16.2 |
| thief | 12 | typed *r* for *f* | −11.4 | −7.0 | −18.4 |
| there | 2,875 | two slips | −5.9 | −13.3 | −19.2 |

*There* is just as common as *their*, but needs two slips. *Thiers* (a surname in one of the source books) needs only a cheap slip, but is very rare. *Their* wins on balance.

![Two kinds of evidence for each candidate](images/evidence.png)

**How to read the chart:** each bar is the evidence against a word. Blue says "this word is rare", and orange says "this slip is unlikely". The shortest bar wins.

**What does the 7 mean?** It decides how much a slip weighs against how common a word is. Because these are logarithms, a slip of cost 1 can only be made up for by a word that is e⁷ ≈ 1,100 times as common.

## How the code works

### 1. Measuring distance with a table

How many slips turn one word into another? [distance.py](src/speller/distance.py) fills in a table one cell at a time, and each cell only needs the finished cells next to it.

![Distance table for thier and their](images/distance-table.png)

Each number is the cheapest way to turn the first letters on the left (what you typed) into the first letters along the top (the real word). The blue cells show the best route: *t* and *h* match for free, *ie* is swapped for a cost of 1, then *r* matches. The answer is in the bottom right corner: **1 slip**.

**One cell in detail.** Take the cell where *thie* meets *thei*. There are four ways to get there, and the code tries them all:

| Move | Comes from | Cost |
|---|---|---|
| remove the last typed letter | the cell above | 1 + 1 = 2 |
| add a letter | the cell on the left | 1 + 1 = 2 |
| change *e* into *i* | the cell diagonally above | 1 + 1 = 2 |
| swap the last two letters | two rows up and two columns left | 0 + 1 = **1** |

The cheapest is written into the cell, together with the name of the move. Those names make it possible to walk back from the last cell and explain the mistake in words:

| Typed | Corrected | What went wrong |
|---|---|---|
| speling | spelling | add l |
| goverment | government | add n |
| definately | definitely | change a to i |
| beleive | believe | swap ei |
| tommorow | tomorrow | remove m, add r |

This way of solving a big problem from small finished ones is called **dynamic programming**. Without it, the computer would have to try every combination of moves.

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

**How were they learned?** By trying. [tune.py](src/speller/tune.py) starts with a cost of 1 for everything. Then it changes one cost at a time, corrects all 270 typos again, and keeps the change if more of them come out right.

One of my own ideas failed in this test. I expected people to get the first letter right, so I added an extra cost for mistakes there. The best value turned out to be 0, which means that the idea did not help.

### 3. Finding candidates quickly

Comparing a typo with all 29,904 words is slow. [checker.py](src/speller/checker.py) uses a shortcut: if two words are within two slips of each other, you can delete up to two letters from each and reach the same string.

```python
for w in self.counts:
    for s in shorten(w, reach):
        self.nearby[s].append(w)
```

All the shortened forms are stored once. After that, finding candidates is a few dictionary lookups. A test checks that this finds exactly the same words as the slow way.

**Why this works.** Take *thier* and *their*. Remove the *i* from both, and both become *ther*. So they meet under the same shortened form, without ever being compared.

A word of five letters has only 16 versions with up to two letters removed. The whole dictionary gives about 880,000 different ones, which takes 3 seconds to prepare. After that, finding the candidates for *thier* takes a hundredth of a second. Comparing it with every word takes more than 2 seconds on my laptop.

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

### How to read these numbers

Each typo comes with the word that the person really meant. The score is simply the share that comes out right, and *almost right* counts as wrong.

- **74% sounds low, but the ceiling is 84%.** For the other 16%, the right word is not in the dictionary, or it is more than two slips away. No choice of costs could fix those.
- **The right word is among the first three suggestions 83% of the time.** That is why phones show you three words and not only one.

## Where it goes wrong

- **It cannot suggest a word it has never seen.** For 43 of the 400 typos, the right word is missing from the dictionary, including *adaptable* and *unresolved*. The dictionary comes from a pile of mostly old books. Counting only words that are present and within two slips, the best possible score is 84%.
- **It ignores typos that are real words.** Type *latter* when you mean *later* and it sees nothing wrong. Fixing that needs the words around it.
- **Common words can win unfairly.** *Plesent* becomes *present*, when the person meant *pleasant*.

## Code map

![Every file and function](docs/code-map.png)

**[Read the full guide](docs/CODE_MAP.md)** to see why each of these 17 functions, classes and methods is there, and what uses it. Every name in the guide links to its code.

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

## Questions you might ask

**Why stop at two slips?** Every extra slip brings in many more candidates, and most of them are nonsense. Two is enough for nearly everything that people type by accident.

**Why does it matter where the letters are on the keyboard?** Hitting the key next door is an easy slip. *thw* is probably *the*, because *w* and *e* are neighbours. The function `neighbours` checks this with the row and the position of each key.

**Would a large language model do better?** For *latter* and *later*, yes, because it reads the whole sentence. But this checker needs no graphics card, answers in about a hundredth of a second, and can explain each correction.

**What would come next?** Looking at the word before and the word after. A model that counts word pairs could already tell that "see you latter" is unusual.

## Credits

- Peter Norvig, [*How to Write a Spelling Corrector*](https://norvig.com/spell-correct.html), for the text, the test files and the starting idea
- Kernighan, Church and Gale, *A Spelling Correction Program Based on a Noisy Channel Model* (1990)
- The deletion shortcut follows Wolf Garbe's SymSpell
