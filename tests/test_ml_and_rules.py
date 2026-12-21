"""Unit tests for the ML classifier, urgency engine and priority engine (no HTTP)."""
import csv, json
from datetime import timedelta
from pathlib import Path
import pytest
from app.database import utcnow
from app.services.classifier import CATEGORIES, classify
from app.services.priority import compute_priority
from app.services.urgency import detect_urgency

ML = Path(__file__).resolve().parents[1] / "ml"


def _rows(name):
    with open(ML / "data" / name, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def test_exactly_six_categories():
    assert CATEGORIES == ["Plumbing", "Electrical", "Security", "Cleanliness", "Lift", "Other"]
    assert {r["category"] for r in _rows("train.csv")} == set(CATEGORIES)


def test_train_and_test_are_disjoint_and_test_has_30_plus():
    train = {r["text"].lower() for r in _rows("train.csv")}
    test = _rows("test.csv")
    assert len(test) >= 30
    assert not any(r["text"].lower() in train for r in test)
    assert {r["category"] for r in test} == set(CATEGORIES)


def test_classifier_accuracy_on_independent_test_set():
    test = _rows("test.csv")
    correct = sum(classify(r["text"])["category"] == r["category"] for r in test)
    assert correct / len(test) >= 0.80, f"accuracy too low: {correct}/{len(test)}"


def test_saved_metrics_have_required_fields():
    m = json.loads((ML / "model" / "metrics.json").read_text())
    for k in ("accuracy", "macro_precision", "macro_recall", "macro_f1", "confusion_matrix"):
        assert k in m


def test_unfamiliar_text_falls_back_to_other_with_flag():
    r = classify("zzz quantum banana xylophone")
    assert r["category"] == "Other" and r["low_confidence"] is True


@pytest.mark.parametrize("text,rule", [
    ("Water is leaking into the electrical panel near the stairs", "water_near_electrics"),
    ("Sparks coming out of the socket in the kitchen", "sparks"),
    ("There is a burning smell from the switch board", "burning_smell"),
    ("People are stuck in the lift between floors", "lift_entrapment"),
    ("Intruder tried to break into the ground floor flat", "security_threat"),
    ("I smell gas leak in the corridor", "gas_leak"),
    ("Live wire hanging near the playground", "electric_shock"),
])
def test_urgent_rules_fire(text, rule):
    r = detect_urgency(text)
    assert r["is_urgent"] and rule in r["matched_rules"] and r["reasons"]


@pytest.mark.parametrize("text", [
    "Garbage not collected for two days", "Tap is dripping in the kitchen",
    "The lift is slow and noisy", "Please repaint the parking lines", "Water leaking from the bathroom tap",
])
def test_non_urgent_not_flagged(text):
    assert detect_urgency(text)["is_urgent"] is False


def test_urgency_independent_of_category():
    text = "Water is leaking into the electrical panel"
    assert classify(text)["category"] in CATEGORIES  # category exists
    assert detect_urgency(text)["risk_level"] == "critical"  # urgency decided by rules only


def test_priority_levels():
    now = utcnow()
    assert compute_priority("critical", now, "Open")["level"] == "Critical"
    assert compute_priority("critical", now - timedelta(days=10), "Open")["level"] == "Critical"
    assert compute_priority("high", now, "Open")["level"] == "High"
    assert compute_priority("none", now, "Open")["level"] == "Low"
    assert compute_priority("none", now - timedelta(days=6), "Open")["level"] == "Medium"
    assert compute_priority("critical", now, "Resolved")["level"] == "Low"
