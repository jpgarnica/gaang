# Model notes — Squad gaang

**Question:** which case attributes predict a Dallas homicide going unsolved?
**Data:** Washington Post homicide file, Dallas, 2007–2017 (`data/wapo_dallas.csv`, 1,567 cases). **Unsolved** = any outcome other than "Closed by arrest," so the 78 cases closed without an arrest count as unsolved.
**Reproduce:** `python -m src.predict`. 75/25 train/test split with `random_state=42`. Every score below is a **test** score: the share of the 392 held-back cases guessed correctly.

| Method | Test accuracy |
|---|---|
| Baseline: always guess the more common outcome ("solved") | 0.538 |
| Logistic regression | 0.518 |
| Neural network (32 and 16 units) | 0.500 |
| Decision tree (4 levels deep) | 0.467 |

## Three sentences

1. Location (longitude and latitude) is associated with a slightly lower probability of a case remaining unsolved farther north and east in the 2007–2017 Dallas data (logistic test accuracy 0.518 vs baseline 0.538), and it was the feature the tree relied on most (57% longitude, 25% latitude); this differs from published research, where case details such as the weapon used, witnesses and drug involvement are linked to clearance (Wellford and Cronin, 2000), and may reflect quirks of the cases the models studied rather than a real geographic pattern, since the tree scored lowest of all (0.467).
2. A later report year is associated with a slightly higher probability of a case remaining unsolved in the 2007–2017 Dallas data (test accuracy 0.518 vs baseline 0.538); this is consistent with recent cases having had less time to reach an arrest before the Post collected its data (2017 has only 45 cases), rather than with a change in how Dallas detectives work cases.
3. When and where a killing happened does not predict whether it ends in an arrest in the 2007–2017 Dallas data (every model scored below the baseline: logistic 0.518, neural net 0.500, tree 0.467 vs 0.538); this neither confirms nor contradicts published research (Wellford and Cronin, 2000), because the Post's Dallas file has no weapon, witness or drug information, no victim–offender relationship and no victim details, and a model can't find what it isn't given.

## What the models didn't have

The handout's feature table uses victim age, sex and race. In the Post's Dallas file, all three read "Unknown" on all 1,567 rows, as in the original download. Dropping rows with unknown age, as the handout does, would have dropped every case, so those three features were left out instead. The models had four features: year, month, latitude and longitude.

## Reference

Wellford, C., and J. Cronin. "Clearing Up Homicide Clearance Rates." *National Institute of Justice Journal*, April 2000. https://www.ojp.gov/pdffiles1/jr000243b.pdf
