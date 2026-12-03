import numpy as np
import pandas as pd
from sklearn.metrics import f1_score

from app.ml.embeddings import encode

df = pd.read_json("data/synthetic/misinformation_claims_synthetic.jsonl", lines=True)
tmpl = df.text.str.replace(r"\b[A-Z][a-z]+( [A-Z][a-z]+)? (LGA-\d|L\d-W\d)\b", "<PLACE>", regex=True) \
               .str.replace(r"\d+", "<N>", regex=True)
df["tmpl"] = tmpl
print(df.label.value_counts().to_dict(), "| distinct templates:", df.tmpl.nunique(), "| claims:", len(df))
print("templates with more than one label:", int((df.groupby("tmpl").label.nunique() > 1).sum()))

rng = np.random.RandomState(42)
groups = df.tmpl.unique()
rng.shuffle(groups)
test_groups = set(groups[: max(1, int(len(groups) * 0.3))])
te = df[df.tmpl.isin(test_groups)]
tr = df[~df.tmpl.isin(test_groups)]
print(f"GROUP SPLIT by template: train {len(tr)} | test {len(te)} | overlap {te.text.isin(tr.text).mean():.2f}")

Etr, Ete = encode(tr.text.tolist()), encode(te.text.tolist())
S = Ete @ Etr.T
top, sim = S.argmax(1), S.max(1)
pred, yte = tr.label.values[top], te.label.values
print("\nunseen-template test, nearest-claim label:")
for t in (0.0, 0.70, 0.80, 0.85, 0.90):
    keep = sim >= t
    if not keep.any():
        print(f"  thr {t:.2f}: no answers")
        continue
    risky = keep & np.isin(pred, ["false", "misleading"])
    prec = (pred[risky] == yte[risky]).mean() if risky.any() else float("nan")
    print(f"  thr {t:.2f}: coverage {keep.mean():.2f} | accuracy {(pred[keep] == yte[keep]).mean():.2f} | "
          f"macroF1 {f1_score(yte[keep], pred[keep], average='macro', zero_division=0):.2f} | precision(false/misleading) {prec:.2f}")
print("\nnote: with few templates, a group split is a harder, more honest test; low coverage here means the tool correctly abstains on claims unlike anything reviewed before.")
