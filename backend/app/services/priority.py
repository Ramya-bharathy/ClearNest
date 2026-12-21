"""Priority engine: combines urgency/safety risk and complaint age.

Score design (simple and explainable):
  safety risk  : critical = 100, high = 60, none = 0
  age points   : +5 per full day open, capped at +30 (only while not resolved)
  Levels       : Critical >= 100, High >= 60, Medium >= 25, Low < 25
A critical safety complaint therefore always ranks Critical, regardless of age.
Resolved complaints are shown as Low (no action needed).
"""
from datetime import datetime
from ..database import utcnow

RISK_POINTS = {"critical": 100, "high": 60, "none": 0}


def compute_priority(risk_level: str, created_at: datetime, status: str, now: datetime | None = None) -> dict:
    if status == "Resolved":
        return {"level": "Low", "score": 0}
    now = now or utcnow()
    days = max((now - created_at).total_seconds() // 86400, 0)
    score = RISK_POINTS.get(risk_level, 0) + min(int(days) * 5, 30)
    level = "Critical" if score >= 100 else "High" if score >= 60 else "Medium" if score >= 25 else "Low"
    return {"level": level, "score": int(score)}
