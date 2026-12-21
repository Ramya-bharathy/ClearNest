"""Analytics computed live from the database (nothing hardcoded)."""
from datetime import timedelta
from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session
from ..database import get_db, utcnow
from ..models import Complaint, User
from ..security import require_admin
from ..services.classifier import CATEGORIES
from ..services.serializers import complaint_out

router = APIRouter(prefix="/api/analytics", tags=["Analytics"])


@router.get("")
def analytics(admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    now = utcnow()
    counts = dict(db.query(Complaint.category, func.count(Complaint.id)).group_by(Complaint.category).all())
    by_category = [{"category": c, "count": counts.get(c, 0)} for c in CATEGORIES]

    status_counts = dict(db.query(Complaint.status, func.count(Complaint.id)).group_by(Complaint.status).all())
    by_status = [{"status": s, "count": status_counts.get(s, 0)} for s in ("Open", "In Progress", "Resolved")]

    # Average resolution time = resolved_at - created_at over currently-resolved complaints
    resolved = db.query(Complaint).filter(Complaint.status == "Resolved", Complaint.resolved_at.isnot(None)).all()
    hours = [(c.resolved_at - c.created_at).total_seconds() / 3600 for c in resolved]
    avg_hours = round(sum(hours) / len(hours), 2) if hours else None

    cutoff = now - timedelta(days=3)
    overdue = (db.query(Complaint).filter(Complaint.status != "Resolved", Complaint.created_at < cutoff)
               .order_by(Complaint.created_at).all())

    loc = (db.query(Complaint.building, Complaint.floor, func.count(Complaint.id))
           .filter(Complaint.building.isnot(None)).group_by(Complaint.building, Complaint.floor).all())
    by_building: dict[str, dict] = {}
    for b, f, n in loc:
        e = by_building.setdefault(b, {"building": b, "count": 0, "floors": []})
        e["count"] += n
        e["floors"].append({"floor": f or "Unspecified", "count": n})
    building_list = sorted(by_building.values(), key=lambda x: -x["count"])

    return {
        "total": sum(counts.values()),
        "urgent_open": db.query(func.count(Complaint.id)).filter(Complaint.is_urgent.is_(True), Complaint.status != "Resolved").scalar(),
        "by_category": by_category, "by_status": by_status,
        "avg_resolution_hours": avg_hours, "resolved_count": len(resolved),
        "pending_over_3_days": {"count": len(overdue), "items": [complaint_out(c, db, admin=True) for c in overdue]},
        "by_building": building_list,
        "pending_reopen_requests": db.query(func.count(Complaint.id)).filter(Complaint.reopen_requested.is_(True)).scalar(),
    }
