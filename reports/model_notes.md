# Model notes — Squad gaang

**The question:** can the basic facts of a Dallas homicide case tell us whether it will go unsolved?

**The data:** 1,567 Dallas homicide cases from the Washington Post, 2007–2017. A case counts as **unsolved** if no one was arrested. That includes 78 cases police closed without an arrest, some of which the FBI would count as cleared.

**The test:** each model studied 75% of the cases, picked at random, then guessed the outcome of the other 25% (392 cases it had never seen). The score is the share of those guesses it got right.

| Method | Guessed right |
|---|---|
| **Simple guess:** call every case "solved" (the more common outcome) | **53.8%** |
| Logistic regression: gives each fact a weight and adds them up | 51.8% |
| Neural network: a layered model that looks for its own patterns | 50.0% |
| Decision tree: a chain of yes-or-no questions | 46.7% |

## What we found

1. **No model beat the simple guess.** Calling every case "solved" was right 53.8% of the time, and all three models did worse. The neural network got 67.1% right on the cases it studied, but only 50.0% on new ones: it memorized its practice cases instead of learning a real pattern.
2. **The tree leaned mostly on location, but the pattern didn't hold up.** About 82% of the tree's decisions came down to where the killing happened. Since the tree had the lowest score of all, those splits most likely reflect quirks in the cases it studied, not a real pattern on the map. The logistic model found cases farther north and east slightly less likely to go unsolved, but the effect was too weak to improve its guesses.
3. **Newer cases were a little more likely to be unsolved.** The likely reason is time: recent cases had less time to reach an arrest before the Post collected its data (2017 has only 45 cases). It doesn't suggest detectives changed how they work.
4. **This doesn't mean the facts of a case don't matter.** Nationally, the weapon and how the victim knew the killer are the strongest clues. The Post's Dallas file has neither, so our models never saw them. A model can't find what it isn't given.

## What the models didn't have

The Post's Dallas file lists victim age, sex and race as "Unknown" on all 1,567 cases. That's how the original download came, not something our code did. Dropping cases with unknown details would have dropped every case, so we left those fields out instead. Each model had four facts per case: the year, the month, and the location (latitude and longitude).

*To rerun:* `python -m src.predict` (75/25 split with `random_state=42`).
