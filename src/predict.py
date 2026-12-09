# src/predict.py
# Week 13 lab: Operation The Model. Run: python -m src.predict
# Question: which case attributes predict a Dallas homicide going unsolved?
# Source: Option A, the Washington Post file. "Solved" = WaPo "Closed by arrest" (arrest only).
import pandas as pd                                     # bring in pandas, nicknamed pd
from sklearn.model_selection import train_test_split    # splits rows into a training pile and a test pile
from sklearn.linear_model import LogisticRegression     # model 1: logistic regression (the boring one that ships)
from sklearn.tree import DecisionTreeClassifier         # model 2: a decision tree (a flowchart of yes/no questions)
from sklearn.neural_network import MLPClassifier        # model 3: a small neural network (the "taste")
from sklearn.pipeline import make_pipeline              # chains steps together: scale first, then fit the model
from sklearn.preprocessing import StandardScaler        # rescales every column to mean 0, standard deviation 1

# --- Step 1: load the WaPo Dallas cases (victim names were already dropped by get_data) ---
w = pd.read_csv("data/wapo_dallas.csv")                          # 1,567 cases, 2007-2017
w["date"] = pd.to_datetime(w.reported_date.astype(str), format="%Y%m%d")   # 20070103 -> text -> a real date
w["year"] = w.date.dt.year                                       # pull out the year: 2007 ... 2017
w["month"] = w.date.dt.month                                     # pull out the month: 1 ... 12
w["age"] = pd.to_numeric(w.victim_age, errors="coerce")          # "Unknown" -> NaN, digits -> numbers
w["unsolved"] = (w.disposition != "Closed by arrest").astype(int)   # target: 1 = no arrest, 0 = arrest

# --- Step 2: check which handout features this file actually has ---
# The Post published no victim details for Dallas: age, sex and race read "Unknown" on every row.
for col in ["victim_age", "victim_sex", "victim_race"]:          # the three victim columns the handout uses
    known = (w[col] != "Unknown").sum()                          # count rows with a real value
    print(f"{col}: {known} of {len(w)} known")                   # prints 0 of 1567 for all three

# The handout drops rows with no age. Here that would drop all 1,567 cases, so age, sex and
# race stay out, and the model gets only what the file has: when (year, month) and where (lat, lon).
cases = w.dropna(subset=["lat", "lon"])                          # a case with no location can't be used
print(f"dropped {len(w) - len(cases)} rows with no coordinates") # 0 for the current file
X = cases[["year", "month", "lat", "lon"]]                       # the feature table: one row per case, 4 columns
y = cases["unsolved"]                                            # the answer key: 1 = unsolved, 0 = solved
print(X.shape, round(y.mean(), 3))                               # rows kept, and the share that are unsolved

# --- Step 3: the honesty split, 75% to train on, 25% held back to grade on ---
X_tr, X_te, y_tr, y_te = train_test_split(       # shuffle the rows, then cut them into two piles
    X, y,                                        # features and answers are split together, row for row
    test_size=0.25,                              # 25% of cases go in the test pile
    random_state=42,                             # fixed shuffle, so the reviewer gets the same split
)
print(f"train rows: {len(X_tr)}, test rows: {len(X_te)}")   # 1175 / 392

# --- Step 4: three models, one honest table ---
models = {                                                   # name -> model, so we can loop over them
    "logistic": make_pipeline(                               # pipeline = scale, then fit
        StandardScaler(),                                    # put year, month, lat, lon on the same scale
        LogisticRegression(max_iter=1000),                   # max_iter: allow enough steps to converge
    ),
    "tree": DecisionTreeClassifier(                          # trees don't need scaling
        max_depth=4,                                         # at most 4 questions deep, so it can't memorize
        random_state=42,                                     # fixed tie-breaking, so results reproduce
    ),
    "mlp": make_pipeline(                                    # neural nets need scaled inputs too
        StandardScaler(),                                    # same scaling as the logistic model
        MLPClassifier(                                       # a small feed-forward neural network
            hidden_layer_sizes=(32, 16),                     # two hidden layers: 32 neurons, then 16
            max_iter=500,                                    # at most 500 passes; it warns it hasn't converged,
                                                             # and per the handout we accept that and report the score as is
            random_state=42,                                 # fixed starting weights, so results reproduce
        ),
    ),
}

results = []                                                 # one dict per model goes in here
for name, m in models.items():                               # train and grade each model in turn
    m.fit(X_tr, y_tr)                                        # learn from the training pile only
    results.append({                                         # record both scores for the table
        "model": name,                                       # which model
        "train": m.score(X_tr, y_tr),                        # accuracy on cases it has seen (NOT quoted)
        "test": m.score(X_te, y_te),                         # accuracy on held-out cases (the only score we quote)
    })
print(pd.DataFrame(results).round(3))                        # the one honest table
baseline = max(y_te.mean(), 1 - y_te.mean())                 # always guess the more common answer
print("baseline (always predict majority):", round(baseline, 3))   # the number every model must beat

# --- Step 5: feature importances, the finding is the WHY, not the score ---
logit = models["logistic"].named_steps["logisticregression"]       # reach inside the pipeline for the model
coefs = pd.Series(logit.coef_[0], index=X.columns).sort_values()   # one coefficient per feature, sorted
print("logistic coefficients (standardized, + = more likely unsolved):")
print(coefs.round(3))                                              # sign = direction, size = strength

tree = models["tree"]                                              # the trained decision tree
imp = pd.Series(tree.feature_importances_, index=X.columns)        # how much each feature drove the tree's splits
imp = imp.sort_values(ascending=False)                             # biggest first
imp.index.name = "feature"                                         # CSV header for the first column
imp.name = "importance"                                            # CSV header for the second column
print("tree feature importances (sum to 1):")
print(imp.round(3).head(10))                                       # top 10 (we only have 4)
imp.to_csv("reports/feature_importances.csv")                      # week 14's Model tab reads this
print("wrote reports/feature_importances.csv")

# --- Step 6: save the scores and counts the dashboard's Model page shows (the app computes nothing) ---
scores = pd.DataFrame(results)                                     # model, train, test
scores.to_csv("reports/model_scores.csv", index=False)             # one row per model
summary = pd.DataFrame([                                           # key, value: the numbers the page explains
    {"key": "cases", "value": len(cases)},                         # 1,567
    {"key": "train_rows", "value": len(X_tr)},                     # 1,175 studied
    {"key": "test_rows", "value": len(X_te)},                      # 392 guessed
    {"key": "unsolved", "value": int(y.sum())},                    # 754 with no arrest
    {"key": "closed_without_arrest", "value": int((cases.disposition == "Closed without arrest").sum())},   # 78
    {"key": "test_solved_pct", "value": round(100 * (1 - y_te.mean()), 1)},   # 53.8: "solved" is more common
    {"key": "baseline", "value": baseline},                        # the score to beat
] + [{"key": f"coef_{name}", "value": round(value, 3)} for name, value in coefs.items()])   # logistic weights
summary.to_csv("reports/model_summary.csv", index=False)
print("wrote reports/model_scores.csv and reports/model_summary.csv")
