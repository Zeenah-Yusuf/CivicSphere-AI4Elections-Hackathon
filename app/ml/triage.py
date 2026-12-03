from pathlib import Path

import joblib

MODEL_PATH = Path("models/triage.joblib")
_model = None


def load() -> None:
    global _model
    _model = joblib.load(MODEL_PATH) if MODEL_PATH.exists() else None


def rule_severity(text: str) -> int:
    t = text.lower()
    if any(k in t for k in ("violence", "attack", "gun", "shoot", "threat", "kill", "snatch")):
        return 4
    if any(k in t for k in ("ballot box", "bribe", "thumb", "intimidat", "result sheet", "tamper")):
        return 3
    if any(k in t for k in ("late", "delay", "shortage", "missing", "fail", "malfunction")):
        return 2
    return 1


def predict(category: str, description: str) -> tuple[int, float]:
    if _model is None:
        return rule_severity(description), 0.0
    proba = _model.predict_proba([f"{category} {description}"])[0]
    i = int(proba.argmax())
    return int(_model.classes_[i]), float(proba[i])
