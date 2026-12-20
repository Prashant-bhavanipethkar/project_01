from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.staticfiles import StaticFiles
from sqlalchemy import func, select, text
from sqlalchemy.orm import Session

from .database import Base, SessionLocal, engine, get_db
from .models import GalleryImage, Reflection, Teaching, Wisdom
from .schemas import (
    GalleryImageOut,
    ReflectionIn,
    ReflectionOut,
    TeachingOut,
    WisdomOut,
)
from .seed import seed

FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create tables and insert starter content on first run
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        seed(db)
    yield


app = FastAPI(title="Aadiyogi API", version="1.0.0", lifespan=lifespan)


@app.get("/api/health")
def health(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    return {"status": "ok", "database": "connected"}


@app.get("/api/gallery", response_model=list[GalleryImageOut])
def list_gallery(db: Session = Depends(get_db)):
    images = db.scalars(select(GalleryImage).order_by(GalleryImage.sort_order)).all()
    return [
        GalleryImageOut(
            id=img.id, title=img.title, url=f"/images/{img.filename}", alt=img.alt,
            author=img.author, license=img.license, source_url=img.source_url,
        )
        for img in images
    ]


@app.get("/api/teachings", response_model=list[TeachingOut])
def list_teachings(db: Session = Depends(get_db)):
    return db.scalars(select(Teaching).order_by(Teaching.sort_order)).all()


@app.get("/api/wisdom/random", response_model=WisdomOut)
def random_wisdom(db: Session = Depends(get_db)):
    item = db.scalar(select(Wisdom).order_by(func.random()).limit(1))
    if item is None:
        raise HTTPException(status_code=404, detail="No wisdom entries found")
    return item


@app.get("/api/reflections", response_model=list[ReflectionOut])
def list_reflections(
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    stmt = select(Reflection).order_by(Reflection.created_at.desc(), Reflection.id.desc()).limit(limit)
    return db.scalars(stmt).all()


@app.post("/api/reflections", response_model=ReflectionOut, status_code=201)
def create_reflection(payload: ReflectionIn, db: Session = Depends(get_db)):
    reflection = Reflection(name=payload.name, message=payload.message)
    db.add(reflection)
    db.commit()
    db.refresh(reflection)
    return reflection


# Serve the frontend (mounted last so /api routes take priority)
app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")
