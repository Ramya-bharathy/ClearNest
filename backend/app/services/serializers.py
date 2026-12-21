"""Turns ORM objects into JSON-friendly dicts, adding derived fields
(priority, recurring-issue flag, timeline)."""
import json, re
from datetime import timedelta
from sqlalchemy.orm import Session
from ..database import utcnow
from ..models import Complaint
from .priority import compute_priority

RECURRING_DAYS = 30
_STOP = {"the", "is", "a", "an", "in", "on", "of", "and", "to", "not", "my", "our", "at", "for", "has", "have", "with", "it", "since", "are", "was"}


def iso(dt):
    return dt.isoformat() + "Z" if dt else None


def _tokens(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z]{3,}", text.lower()) if w not in _STOP}


def similarity(a: str, b: str) -> float:
    ta, tb = _tokens(a), _tokens(b)
    return len(ta & tb) / len(ta | tb) if ta and tb else 0.0


def find_recurring(db: Session, c: Complaint) -> list[Complaint]:
    """Other complaints in the last 30 days with the same category AND building,
    on the same floor or same location, with similar wording (Jaccard >= 0.2)."""
    if not c.building:
        return []
    since = c.created_at - timedelta(days=RECURRING_DAYS)
    candidates = (db.query(Complaint)
                  .filter(Complaint.id != c.id, Complaint.category == c.category,
                          Complaint.building == c.building, Complaint.created_at >= since)
                  .all())
    out = []
    for o in candidates:
        same_place = (c.floor and o.floor == c.floor) or (c.location and o.location and o.location.lower() == c.location.lower())
        if same_place and similarity(c.title + " " + c.description, o.title + " " + o.description) >= 0.2:
            out.append(o)
    return out


def timeline(c: Complaint) -> list[dict]:
    labels = {"submitted": "Complaint submitted", "work_started": "Work started", "resolved": "Complaint resolved",
              "reopen_requested": "Reopen requested by resident", "reopened": "Complaint reopened",
              "reopen_rejected": "Reopen request declined", "status_changed": "Status changed"}
    return [{"event": h.event_type, "label": labels.get(h.event_type, h.event_type),
             "old_status": h.old_status, "new_status": h.new_status, "note": h.note,
             "by": h.actor.name if h.actor else None, "at": iso(h.created_at)} for h in c.history]


def complaint_out(c: Complaint, db: Session, admin: bool = False, detail: bool = False) -> dict:
    pr = compute_priority(c.risk_level, c.created_at, c.status)
    age_days = (utcnow() - c.created_at).days
    d = {
        "id": c.id, "title": c.title, "description": c.description, "building": c.building, "floor": c.floor,
        "location": c.location, "image_url": f"/uploads/{c.image_path}" if c.image_path else None,
        "category": c.category, "confidence": round(c.confidence * 100, 1), "low_confidence": c.low_confidence,
        "is_urgent": c.is_urgent, "risk_level": c.risk_level,
        "urgency_reasons": json.loads(c.urgency_reasons) if c.urgency_reasons else [],
        "priority": pr["level"], "priority_score": pr["score"],
        "status": c.status, "age_days": age_days, "overdue": c.status != "Resolved" and age_days > 3,
        "reopen_requested": c.reopen_requested, "reopen_reason": c.reopen_reason, "reopen_count": c.reopen_count,
        "created_at": iso(c.created_at), "updated_at": iso(c.updated_at), "resolved_at": iso(c.resolved_at),
        "resident_name": c.resident.name if c.resident else None,
    }
    if admin:
        rec = find_recurring(db, c)
        d["recurring"] = bool(rec)
        d["recurring_count"] = len(rec)
        d["resident_email"] = c.resident.email if c.resident else None
        d["resident_flat"] = c.resident.flat if c.resident else None
    if detail:
        d["timeline"] = timeline(c)
        d["resolutions"] = [{
            "id": r.id, "description": r.description, "actions_taken": r.actions_taken,
            "resolved_by": r.resolver.name if r.resolver else None, "resolved_at": iso(r.resolved_at),
            "feedback": ({"rating": r.feedback.rating, "comment": r.feedback.comment,
                          "issue_fixed": r.feedback.issue_fixed, "created_at": iso(r.feedback.created_at)}
                         if r.feedback else None)} for r in c.resolutions]
        d["awaiting_feedback"] = bool(c.status == "Resolved" and c.resolutions and not c.resolutions[-1].feedback)
        if admin:
            d["recurring_with"] = [{"id": o.id, "title": o.title, "status": o.status, "created_at": iso(o.created_at)}
                                   for o in find_recurring(db, c)]
    return d
