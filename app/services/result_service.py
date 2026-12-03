import pandas as pd
from sklearn.ensemble import IsolationForest
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import audit
from app.models import Result, ResultFlag, ReviewItem

VOTES = ["votes_a", "votes_b", "votes_c", "votes_d", "votes_e"]
NUM = VOTES + ["rejected_votes", "accredited_voters"]
COLS = ["pu_id", "registered_voters"] + NUM

EXPLAIN = {
    "accredited_exceeds_registered": "More voters are recorded as accredited than are registered at this unit.",
    "sum_mismatch": "Votes plus rejected votes do not add up to the accredited total.",
    "digit_transposition": "The totals do not add up, but swapping two adjacent digits in one figure would fix it; consistent with a data-entry slip.",
    "suspicious_round_numbers": "Most figures on this sheet are round numbers, which is unusual for counted data.",
    "duplicated_from_previous_unit": "The figures are identical to the previous unit's sheet.",
    "statistical_outlier": "Turnout, rejected-vote rate or party shares are unusual compared with other units.",
}
BENIGN = {
    "accredited_exceeds_registered": ["Outdated register figure copied onto the sheet", "Typing error in one of the two figures"],
    "sum_mismatch": ["Arithmetic or transcription slip", "A figure recorded in the wrong box"],
    "digit_transposition": ["Two digits typed in the wrong order"],
    "suspicious_round_numbers": ["Approximate figures entered under time pressure", "Small unit with naturally low counts"],
    "duplicated_from_previous_unit": ["Sheet copied or photographed twice", "Coincidence in a very small unit"],
    "statistical_outlier": ["Genuine local variation", "Unit with unusual demographics"],
}
NOTE = "Flags are prompts for human review, not findings or accusations."


def _swaps(n: int) -> list[int]:
    s, out = str(n), []
    for i in range(len(s) - 1):
        if s[i] != s[i + 1]:
            t = s[:i] + s[i + 1] + s[i] + s[i + 2:]
            if t[0] != "0" or len(t) == 1:
                out.append(int(t))
    return out


def _transposition(r: dict) -> bool:
    for f in NUM:
        for alt in _swaps(r[f]):
            v = {**r, f: alt}
            if sum(v[c] for c in VOTES) + v["rejected_votes"] == v["accredited_voters"]:
                return True
    return False


def _row_flags(r: dict, prev: dict | None) -> list[tuple[str, float]]:
    flags = []
    total = sum(r[c] for c in VOTES) + r["rejected_votes"]
    if r["accredited_voters"] > r["registered_voters"]:
        flags.append(("accredited_exceeds_registered", 1.0))
    if total != r["accredited_voters"]:
        flags.append(("digit_transposition" if _transposition(r) else "sum_mismatch", 1.0))
    nz = [r[c] for c in NUM if r[c] > 0]
    if len(nz) >= 5 and sum(n % 10 == 0 for n in nz) / len(nz) >= 0.8:
        flags.append(("suspicious_round_numbers", 0.6))
    if prev is not None and total > 0 and all(r[c] == prev[c] for c in NUM):
        flags.append(("duplicated_from_previous_unit", 0.9))
    return flags


def _stat_outliers(df: pd.DataFrame) -> dict[str, float]:
    reg = df.registered_voters.clip(lower=1)
    acc = df.accredited_voters.clip(lower=1)
    tot = df[VOTES].sum(axis=1).clip(lower=1)
    X = pd.DataFrame({"turnout": df.accredited_voters / reg, "rej": df.rejected_votes / acc,
                      **{f"s_{c}": df[c] / tot for c in VOTES}})
    iso = IsolationForest(n_estimators=200, contamination=0.03, random_state=42).fit(X)
    pred, score = iso.predict(X), -iso.score_samples(X)
    return {pu: float(s) for pu, p, s in zip(df.pu_id, pred, score) if p == -1}


def _flag(pu_id: str | None, rule: str, score: float) -> dict:
    return {"pu_id": pu_id, "rule": rule, "score": score, "priority": "low" if rule == "statistical_outlier" else "high",
            "explanation": EXPLAIN[rule], "benign_explanations": BENIGN[rule]}


def analyze(df: pd.DataFrame, with_stats: bool = True) -> list[dict]:
    df = df[COLS].sort_values("pu_id").reset_index(drop=True)
    recs = [{k: (v if k == "pu_id" else int(v)) for k, v in r.items()} for r in df.to_dict("records")]
    out = []
    for i, r in enumerate(recs):
        for rule, score in _row_flags(r, recs[i - 1] if i else None):
            out.append(_flag(r["pu_id"], rule, score))
    if with_stats and len(df) >= 50:
        for pu, s in _stat_outliers(df).items():
            out.append(_flag(pu, "statistical_outlier", round(min(0.5, s), 3)))
    return out


def analyze_one(rec: dict) -> list[dict]:
    return [_flag(None, rule, score) for rule, score in _row_flags({k: int(v) for k, v in rec.items()}, None)]


async def scan_all(db: AsyncSession) -> dict:
    rows = (await db.execute(select(Result))).scalars().all()
    df = pd.DataFrame([{c: getattr(r, c) for c in COLS} for r in rows])
    flags = analyze(df)
    await db.execute(delete(ResultFlag).where(ResultFlag.status == "open"))
    await db.execute(delete(ReviewItem).where(ReviewItem.source_module == "result", ReviewItem.status == "open"))
    by_unit: dict[str, list[dict]] = {}
    for f in flags:
        by_unit.setdefault(f["pu_id"], []).append(f)
    items, high_units, watch_units = [], 0, 0
    for pu, fl in by_unit.items():
        high = [x for x in fl if x["priority"] == "high"]
        if high:
            high_units += 1
            items.append(dict(source_module="result", ref_id=pu, pu_id=pu, priority=max(x["score"] for x in high),
                              summary="; ".join(sorted({x["rule"] for x in high})), status="open"))
        else:
            watch_units += 1
            items.append(dict(source_module="result", ref_id=pu, pu_id=pu, priority=0.3 * max(x["score"] for x in fl),
                              summary="WATCHLIST (statistical only, needs corroboration): " + "; ".join(sorted({x["rule"] for x in fl})),
                              status="open"))
    if flags:
        await db.execute(ResultFlag.__table__.insert(), [
            dict(pu_id=f["pu_id"], rule=f["rule"], explanation=f["explanation"],
                 benign_explanations=f["benign_explanations"], score=f["score"], status="open") for f in flags])
        await db.execute(ReviewItem.__table__.insert(), items)
    by_rule: dict[str, int] = {}
    for f in flags:
        by_rule[f["rule"]] = by_rule.get(f["rule"], 0) + 1
    n = max(len(df), 1)
    await audit.append(db, "result_checker", "scan_completed", {
        "units_scanned": len(df), "units_high": high_units, "units_watchlist": watch_units, "flags": len(flags)})
    await db.commit()
    return {"units_scanned": len(df), "units_flagged_high": high_units, "units_on_watchlist": watch_units,
            "flags_by_rule": by_rule, "alerts_per_1000_high": round(1000 * high_units / n, 1),
            "alerts_per_1000_watchlist": round(1000 * watch_units / n, 1), "note": NOTE}
