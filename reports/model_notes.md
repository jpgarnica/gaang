# Model notes — Squad gaang

**Question:** which case attributes predict a Dallas homicide going unsolved?
**Data:** Washington Post homicide file, Dallas, 2007–2017 (`data/wapo_dallas.csv`, 1,567 cases). **Unsolved** = any WaPo disposition other than "Closed by arrest" (arrest only). Under this rule, the 78 "Closed without arrest" cases count as unsolved, even though the FBI definition would count some of them as cleared.
**Reproduce:** `python -m src.predict`. 75/25 train/test split with `random_state=42`. Every number below is a **test** score unless it is labeled otherwise.

| model | test accuracy |
|---|---|
| logistic regression | 0.518 |
| decision tree (depth 4) | 0.467 |
| neural net (MLP 32-16) | 0.500 |
| baseline: always predict the majority answer | 0.538 |

## Three sentences

1. Location is the feature the tree relied on most (importance 0.57 for longitude, 0.25 for latitude). The logistic model links cases further north and east with a slightly lower probability of remaining unsolved in the 2007–2017 Dallas data, but neither model beats the baseline (test accuracy 0.518 logistic and 0.467 tree vs baseline 0.538). This differs from the national pattern, where weapon and victim-offender relationship dominate. The tree's location splits may reflect neighborhood noise it memorized from the training cases rather than a real geographic pattern.
2. A later report year is associated with a slightly higher probability of a case remaining unsolved in the 2007–2017 Dallas data (logistic coefficient +0.052; test accuracy 0.518 vs baseline 0.538). This is consistent with recent cases having had less time to reach an arrest before the Post collected its data (2017 has only 45 cases) rather than with a change in how Dallas detectives work cases.
3. In this file, when and where a killing happened does not predict whether it ends in an arrest. All three models score below the baseline on held-out cases (logistic 0.518, tree 0.467, neural net 0.500 vs baseline 0.538), and the neural net's 0.671 on its own training cases is memorization, not skill. This neither confirms nor contradicts the national pattern: the Post's Dallas rows carry no weapon, no victim-offender relationship, and no victim age, sex or race, and our model cannot find what it was not given.

## What the model was not given

The handout's feature table uses victim age, sex and race. In the Post's Dallas file, all three read "Unknown" on all 1,567 rows; the original download has them that way, so `get_data.py` did not cause it. Dropping rows with unknown age, as the handout does, would have dropped every case. So no rows were lost, but three features were lost entirely. The model had four features: year, month, latitude, longitude.

## Cross-examination

The two strongest attacks received in cross-examination were: **[TO FILL IN after class: attack 1]** and **[TO FILL IN after class: attack 2]**. Our responses: **[TO FILL IN after class]**.
