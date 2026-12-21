"""Train the ClearNest complaint classifier (TF-IDF + Logistic Regression).

Run from the ml/ folder:  python train.py
Outputs: model/classifier.joblib, model/metrics.json, model/confusion_matrix.csv
"""
import json
from pathlib import Path
import joblib, pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.pipeline import Pipeline

CATEGORIES = ["Plumbing", "Electrical", "Security", "Cleanliness", "Lift", "Other"]
BASE = Path(__file__).parent
MODEL_DIR = BASE / "model"
MODEL_DIR.mkdir(exist_ok=True)

train = pd.read_csv(BASE / "data" / "train.csv")
test = pd.read_csv(BASE / "data" / "test.csv")
assert set(train.category) == set(CATEGORIES), "training data must contain exactly the 6 categories"

pipe = Pipeline([
    ("tfidf", TfidfVectorizer(lowercase=True, ngram_range=(1, 2), sublinear_tf=True, stop_words="english")),
    ("clf", LogisticRegression(C=10, max_iter=2000)),
])
pipe.fit(train.text, train.category)
joblib.dump(pipe, MODEL_DIR / "classifier.joblib")

pred = pipe.predict(test.text)
report = classification_report(test.category, pred, labels=CATEGORIES, output_dict=True, zero_division=0)
cm = confusion_matrix(test.category, pred, labels=CATEGORIES)
metrics = {
    "train_size": len(train), "test_size": len(test),
    "accuracy": accuracy_score(test.category, pred),
    "macro_precision": report["macro avg"]["precision"],
    "macro_recall": report["macro avg"]["recall"],
    "macro_f1": report["macro avg"]["f1-score"],
    "per_class": {c: {k: report[c][k] for k in ("precision", "recall", "f1-score", "support")} for c in CATEGORIES},
    "labels": CATEGORIES, "confusion_matrix": cm.tolist(),
}
(MODEL_DIR / "metrics.json").write_text(json.dumps(metrics, indent=2))
pd.DataFrame(cm, index=[f"true_{c}" for c in CATEGORIES], columns=[f"pred_{c}" for c in CATEGORIES]).to_csv(MODEL_DIR / "confusion_matrix.csv")

print(f"Trained on {len(train)} examples, evaluated on {len(test)} INDEPENDENT test examples")
print(f"Accuracy: {metrics['accuracy']:.3f}")
print(classification_report(test.category, pred, labels=CATEGORIES, zero_division=0))
print("Confusion matrix (rows=true, cols=predicted):", CATEGORIES)
print(cm)
