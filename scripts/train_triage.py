from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.calibration import CalibratedClassifierCV
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score, mean_absolute_error
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.pipeline import make_pipeline

df = pd.read_csv("data/synthetic/incident_reports_synthetic.csv")
df["text"] = df.category + " " + df.description
y = df.severity_0_4.values
print(f"rows {len(df)} | severity counts {dict(df.severity_0_4.value_counts().sort_index())}")
print("\nseverity by category:\n", pd.crosstab(df.category, df.severity_0_4))
print("\nmean description length by severity:", df.groupby("severity_0_4").description.apply(lambda s: s.str.len().mean()).round(1).to_dict())
norm = df.description.str.replace(r"[A-Z][a-z]+( [A-Z][a-z]+)? L\d-W\d", "<PLACE>", regex=True)
print("template descriptions:", norm.nunique(), "| templates with more than one severity:", int((df.groupby(norm).severity_0_4.nunique() > 1).sum()))

skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)


def ece(proba, true_idx, bins=10):
    conf, pred = proba.max(1), proba.argmax(1)
    err, edges = 0.0, np.linspace(0, 1, bins + 1)
    for lo, hi in zip(edges[:-1], edges[1:]):
        m = (conf > lo) & (conf <= hi)
        if m.any():
            err += m.mean() * abs((pred[m] == true_idx[m]).mean() - conf[m].mean())
    return err


def report(name, pred, proba=None):
    high = y >= 3
    line = (f"{name:28} acc {(pred == y).mean():.3f} | macroF1 {f1_score(y, pred, average='macro'):.3f} | "
            f"MAE {mean_absolute_error(y, pred):.3f} | recall(sev>=3) {(pred[high] >= 3).mean():.3f}")
    if proba is not None:
        line += f" | ECE {ece(proba, np.searchsorted(np.unique(y), y)):.3f}"
    print(line)


print("\nout-of-fold results (5-fold):")
report("majority class", np.full(len(y), pd.Series(y).mode()[0]))
cat_pred = np.empty(len(y), dtype=int)
for tr, te in skf.split(df, y):
    mode = df.iloc[tr].groupby("category").severity_0_4.agg(lambda s: s.mode()[0])
    cat_pred[te] = df.iloc[te].category.map(mode).fillna(pd.Series(y[tr]).mode()[0]).astype(int).values
report("category majority (ceiling)", cat_pred)


def make(C):
    return make_pipeline(TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True), LogisticRegression(C=C, max_iter=3000, class_weight="balanced"))


best = None
for C in (0.3, 1.0, 3.0):
    proba = cross_val_predict(make(C), df.text, y, cv=skf, method="predict_proba")
    pred = np.unique(y)[proba.argmax(1)]
    report(f"tfidf+logreg C={C}", pred, proba)
    score = f1_score(y, pred, average="macro")
    if best is None or score > best[0]:
        best = (score, C)

cal = CalibratedClassifierCV(make(best[1]), method="sigmoid", cv=5)
proba = cross_val_predict(cal, df.text, y, cv=skf, method="predict_proba")
report(f"calibrated C={best[1]}", np.unique(y)[proba.argmax(1)], proba)

Path("models").mkdir(exist_ok=True)
joblib.dump(CalibratedClassifierCV(make(best[1]), method="sigmoid", cv=5).fit(df.text, y), "models/triage.joblib")
print(f"\nSaved models/triage.joblib (C={best[1]})")
