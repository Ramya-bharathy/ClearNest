import json, uuid
from pathlib import Path
from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile, status
from sqlalchemy import or_
from sqlalchemy.orm import Session
from ..config import settings
from ..database import get_db, utcnow
from ..models import Complaint, Feedback, Resolution, StatusHistory, User
from ..schemas import FeedbackIn, ReopenDecisionIn, ReopenIn, StatusUpdateIn
from ..security import get_current_user, require_admin, require_resident
from ..services.classifier import CATEGORIES, classify
from ..services.serializers import complaint_out
from ..services.urgency import RULE_DESCRIPTIONS, detect_urgency

router = APIRouter(prefix="/api", tags=["Complaints"])
ALLOWED = {".jpg": b"\xff\xd8\xff", ".jpeg": b"\xff\xd8\xff", ".png": b"\x89PNG", ".webp": b"RIFF"}


def _save_image(file: UploadFile) -> str:
    ext = Path(file.filename or "").suffix.lower()
    if ext not in ALLOWED:
        raise HTTPException(422, "Photo must be a .jpg, .jpeg, .png or .webp image")
    data = file.file.read(settings.MAX_UPLOAD_MB * 1024 * 1024 + 1)
    if len(data) > settings.MAX_UPLOAD_MB * 1024 * 1024:
        raise HTTPException(413, f"Photo is larger than {settings.MAX_UPLOAD_MB} MB")
    if not data.startswith(ALLOWED[ext]):
        raise HTTPException(422, "File content does not match an image type")
    name = f"{uuid.uuid4().hex}{ext}"  # random name: never trust the client's filename
    upload_dir = Path(settings.UPLOAD_DIR); upload_dir.mkdir(parents=True, exist_ok=True)
    (upload_dir / name).write_bytes(data)
    return name


def _get_complaint(db: Session, cid: int) -> Complaint:
    c = db.get(Complaint, cid)
    if not c:
        raise HTTPException(404, "Complaint not found")
    return c


def _event(db, c, event_type, user, old=None, new=None, note=None):
    db.add(StatusHistory(complaint_id=c.id, event_type=event_type, old_status=old, new_status=new,
                         changed_by=user.id if user else None, note=note))


@router.get("/categories")
def categories():
    return {"categories": CATEGORIES}


@router.get("/urgency/rules")
def urgency_rules(_: User = Depends(get_current_user)):
    return {"rules": [{"name": k, "description": v} for k, v in RULE_DESCRIPTIONS.items()]}


@router.post("/complaints", status_code=201)
def create_complaint(
    title: str = Form(..., min_length=3, max_length=150),
    description: str = Form(..., min_length=10, max_length=2000),
    building: str | None = Form(None, max_length=50),
    floor: str | None = Form(None, max_length=20),
    location: str | None = Form(None, max_length=100),
    image: UploadFile | None = File(None),
    user: User = Depends(require_resident), db: Session = Depends(get_db),
):
    text = f"{title.strip()}. {description.strip()}"
    ai = classify(text)
    urg = detect_urgency(text)
    image_name = _save_image(image) if image and image.filename else None
    c = Complaint(user_id=user.id, title=title.strip(), description=description.strip(),
                  building=(building or user.building), floor=(floor or user.floor), location=location,
                  image_path=image_name, category=ai["category"], confidence=ai["confidence"],
                  low_confidence=ai["low_confidence"], is_urgent=urg["is_urgent"], risk_level=urg["risk_level"],
                  urgency_reasons=json.dumps(urg["reasons"]), status="Open")
    db.add(c); db.flush()
    _event(db, c, "submitted", user, None, "Open", "Complaint submitted")
    db.commit(); db.refresh(c)
    return complaint_out(c, db, detail=True)


@router.get("/complaints/mine")
def my_complaints(user: User = Depends(require_resident), db: Session = Depends(get_db)):
    rows = db.query(Complaint).filter(Complaint.user_id == user.id).order_by(Complaint.created_at.desc()).all()
    return [complaint_out(c, db) for c in rows]


@router.get("/complaints")
def list_complaints(
    q: str | None = None, category: str | None = None, status_: str | None = Query(None, alias="status"),
    urgent: bool | None = None, building: str | None = None,
    admin: User = Depends(require_admin), db: Session = Depends(get_db),
):
    query = db.query(Complaint)
    if q:
        like = f"%{q.strip()}%"
        query = query.filter(or_(Complaint.title.like(like), Complaint.description.like(like),
                                 Complaint.location.like(like), Complaint.building.like(like)))
    if category:
        if category not in CATEGORIES: raise HTTPException(422, "Unknown category")
        query = query.filter(Complaint.category == category)
    if status_:
        if status_ not in ("Open", "In Progress", "Resolved"): raise HTTPException(422, "Unknown status")
        query = query.filter(Complaint.status == status_)
    if urgent is not None:
        query = query.filter(Complaint.is_urgent == urgent)
    if building:
        query = query.filter(Complaint.building == building)
    out = [complaint_out(c, db, admin=True) for c in query.all()]
    out.sort(key=lambda d: (-d["priority_score"], d["created_at"]))
    return out


@router.get("/complaints/{cid}")
def get_complaint(cid: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    c = _get_complaint(db, cid)
    if user.role != "admin" and c.user_id != user.id:
        raise HTTPException(403, "You can only view your own complaints")
    return complaint_out(c, db, admin=user.role == "admin", detail=True)


NEXT = {"Open": "In Progress", "In Progress": "Resolved"}


@router.patch("/complaints/{cid}/status")
def update_status(cid: int, data: StatusUpdateIn, admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    c = _get_complaint(db, cid)
    if c.reopen_requested:
        raise HTTPException(409, "A reopen request is pending: approve or decline it first")
    if NEXT.get(c.status) != data.status:
        raise HTTPException(409, f"Invalid transition: {c.status} → {data.status}. Workflow is Open → In Progress → Resolved")
    old = c.status
    if data.status == "Resolved":
        if not (data.resolution_description and data.actions_taken):
            raise HTTPException(422, "Resolving requires resolution_description and actions_taken")
        now = utcnow()
        c.resolved_at = now
        db.add(Resolution(complaint_id=c.id, description=data.resolution_description.strip(),
                          actions_taken=data.actions_taken.strip(), resolved_by=admin.id, resolved_at=now))
    c.status = data.status
    _event(db, c, "work_started" if data.status == "In Progress" else "resolved", admin, old, data.status, data.note)
    db.commit(); db.refresh(c)
    return complaint_out(c, db, admin=True, detail=True)


@router.post("/complaints/{cid}/feedback", status_code=201)
def give_feedback(cid: int, data: FeedbackIn, user: User = Depends(require_resident), db: Session = Depends(get_db)):
    c = _get_complaint(db, cid)
    if c.user_id != user.id:
        raise HTTPException(403, "You can only review your own complaints")
    if c.status != "Resolved" or not c.resolutions:
        raise HTTPException(409, "Feedback is only possible after a complaint is resolved")
    res = c.resolutions[-1]
    if res.feedback:
        raise HTTPException(409, "You already gave feedback for this resolution")
    db.add(Feedback(complaint_id=c.id, resolution_id=res.id, user_id=user.id, rating=data.rating,
                    comment=data.comment, issue_fixed=data.issue_fixed))
    db.commit(); db.refresh(c)
    return complaint_out(c, db, detail=True)


@router.post("/complaints/{cid}/reopen")
def request_reopen(cid: int, data: ReopenIn, user: User = Depends(require_resident), db: Session = Depends(get_db)):
    c = _get_complaint(db, cid)
    if c.user_id != user.id:
        raise HTTPException(403, "You can only reopen your own complaints")
    if c.status != "Resolved":
        raise HTTPException(409, "Only resolved complaints can be reopened")
    if c.reopen_requested:
        raise HTTPException(409, "A reopen request is already pending")
    c.reopen_requested, c.reopen_reason = True, data.reason.strip()
    _event(db, c, "reopen_requested", user, "Resolved", "Resolved", data.reason.strip())
    db.commit(); db.refresh(c)
    return complaint_out(c, db, detail=True)


@router.patch("/complaints/{cid}/reopen-decision")
def decide_reopen(cid: int, data: ReopenDecisionIn, admin: User = Depends(require_admin), db: Session = Depends(get_db)):
    c = _get_complaint(db, cid)
    if not c.reopen_requested:
        raise HTTPException(409, "There is no pending reopen request")
    c.reopen_requested = False
    if data.approve:
        c.status, c.resolved_at = "Open", None
        c.reopen_count += 1
        _event(db, c, "reopened", admin, "Resolved", "Open", data.note or "Reopen request approved")
    else:
        _event(db, c, "reopen_rejected", admin, "Resolved", "Resolved", data.note or "Reopen request declined")
    db.commit(); db.refresh(c)
    return complaint_out(c, db, admin=True, detail=True)
