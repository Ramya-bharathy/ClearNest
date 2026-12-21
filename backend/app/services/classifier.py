"""Loads the trained TF-IDF + Logistic Regression model and classifies complaints.

Unfamiliar text: if the model's top probability is below LOW_CONFIDENCE the
complaint is filed under "Other" and flagged low_confidence=True so admins know
a human should review it.
"""
from pathlib import Path
import joblib

CATEGORIES = ["Plumbing", "Electrical", "Security", "Cleanliness", "Lift", "Other"]
MODEL_PATH = Path(__file__).resolve().parents[3] / "ml" / "model" / "classifier.joblib"
LOW_CONFIDENCE = 0.35

_model = None


def _load():
    global _model
    if _model is None:
        if not MODEL_PATH.exists():
            raise RuntimeError(f"Model not found at {MODEL_PATH}. Run `python train.py` inside the ml/ folder first.")
        _model = joblib.load(MODEL_PATH)
    return _model


def classify(text: str) -> dict:
    model = _load()
    probs = model.predict_proba([text])[0]
    classes = list(model.classes_)
    best = max(range(len(classes)), key=lambda i: probs[i])
    category, confidence = classes[best], float(probs[best])
    low = confidence < LOW_CONFIDENCE
    if low:
        category = "Other"
    return {"category": category, "confidence": round(confidence, 4), "low_confidence": low}
