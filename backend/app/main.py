"""FastAPI entry point. Run:  uvicorn app.main:app --reload   (from the backend/ folder)"""
from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from .config import settings
from .database import Base, engine
from .routes import analytics, auth, complaints

Base.metadata.create_all(bind=engine)  # creates tables if they do not exist yet
Path(settings.UPLOAD_DIR).mkdir(parents=True, exist_ok=True)

app = FastAPI(title="ClearNest API", version="1.0.0", description="Smart Complaint Tracker for Apartments")
app.add_middleware(CORSMiddleware, allow_origins=[settings.FRONTEND_ORIGIN, "http://127.0.0.1:5173"],
                   allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
app.include_router(auth.router)
app.include_router(complaints.router)
app.include_router(analytics.router)
app.mount("/uploads", StaticFiles(directory=settings.UPLOAD_DIR), name="uploads")


@app.get("/api/health", tags=["Health"])
def health():
    return {"status": "ok"}
