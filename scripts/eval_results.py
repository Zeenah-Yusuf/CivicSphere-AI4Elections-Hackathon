import collections

import pandas as pd

from app.services.result_service import analyze

df = pd.read_csv("data/synthetic/results_synthetic.csv").rename(columns=str.lower)
lab = pd.read_csv("data/synthetic/anomaly_labels_HELD_OUT.csv").set_index("pu_id")["anomaly_type"].to_dict()
HIGH = {"accredited_exceeds_registered", "sum_mismatch", "digit_transposition", "suspicious_round_numbers", "duplicated_from_previous_unit"}
fl = collections.defaultdict(set)
for f in analyze(df):
    fl[f["pu_id"]].add(f["rule"])
true = {pu for pu, t in lab.items() if t != "none"}
high = {pu for pu, rs in fl.items() if rs & HIGH}
watch = {pu for pu, rs in fl.items() if rs and not rs & HIGH}
n = len(df)

print(f"units {n} | true anomalies {len(true)} ({100 * len(true) / n:.1f}% base rate)")
tp = len(high & true)
print(f"\nHIGH-PRIORITY QUEUE (rules): flagged {len(high)} | precision {tp / max(len(high), 1):.2f} | recall {tp / len(true):.2f} | alerts/1000 {1000 * len(high) / n:.1f}")
wt = len(watch & true)
print(f"WATCHLIST (statistical only): units {len(watch)} | true anomalies among them {wt} | watchlist precision {wt / max(len(watch), 1):.2f} | "
      f"alerts/1000 {1000 * len(watch) / n:.1f}")
print(f"RECALL if both queues are reviewed: {len((high | watch) & true) / len(true):.2f} "
      f"(statistical layer adds {len((watch & true) - high)} anomalies the rules missed)")
print("\nper anomaly type (n | caught by rules | exact rule | watchlist only)")
for t in sorted(set(lab.values()) - {"none"}):
    us = [pu for pu, x in lab.items() if x == t]
    print(f"  {t:32} {len(us):3} | {sum(1 for u in us if fl[u] & HIGH):3} | {sum(1 for u in us if t in fl[u]):3} | "
          f"{sum(1 for u in us if fl[u] and not fl[u] & HIGH):3}")
print("\nhigh-priority false alarms by rule (flagged, labelled 'none')")
print(" ", dict(collections.Counter(r for pu, rs in fl.items() if lab.get(pu) == "none" for r in rs & HIGH)) or "none")
print("watchlist false alarms:", len(watch - true))
