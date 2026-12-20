from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated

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

DB = Annotated[Session, Depends(get_db)]

FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create tables and insert starter content on first run
    Base.metadata.create_all(bind=engine)
    # Small migration for databases created before photos had a category
    with engine.begin() as conn:
        conn.execute(text(
            "ALTER TABLE gallery_images "
            "ADD COLUMN IF NOT EXISTS category VARCHAR(40) NOT NULL DEFAULT 'aadiyogi'"
        ))
    with SessionLocal() as db:
        seed(db)
    yield


app = FastAPI(title="Aadiyogi API", version="1.0.0", lifespan=lifespan)


@app.get("/api/health")
def health(db: DB):
    db.execute(text("SELECT 1"))
    return {"status": "ok", "database": "connected"}


@app.get("/api/gallery", response_model=list[GalleryImageOut])
def list_gallery(
    db: DB,
    category: Annotated[str | None, Query(max_length=40, description="e.g. aadiyogi or mahashivratri")] = None,
):
    stmt = select(GalleryImage).order_by(GalleryImage.category, GalleryImage.sort_order)
    if category:
        stmt = stmt.where(GalleryImage.category == category)
    return [
        GalleryImageOut(
            id=img.id, title=img.title, url=f"/images/{img.filename}", alt=img.alt,
            author=img.author, license=img.license, source_url=img.source_url,
            category=img.category,
        )
        for img in db.scalars(stmt)
    ]


@app.get("/api/teachings", response_model=list[TeachingOut])
def list_teachings(db: DB):
    return db.scalars(select(Teaching).order_by(Teaching.sort_order)).all()


@app.get("/api/wisdom/random", response_model=WisdomOut)
def random_wisdom(db: DB):
    item = db.scalar(select(Wisdom).order_by(func.random()).limit(1))
    if item is None:
        raise HTTPException(status_code=404, detail="No wisdom entries found")
    return item


@app.get("/api/reflections", response_model=list[ReflectionOut])
def list_reflections(
    db: DB,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
):
    stmt = select(Reflection).order_by(Reflection.created_at.desc(), Reflection.id.desc()).limit(limit)
    return db.scalars(stmt).all()


@app.post("/api/reflections", response_model=ReflectionOut, status_code=201)
def create_reflection(payload: ReflectionIn, db: DB):
    reflection = Reflection(name=payload.name, message=payload.message)
    db.add(reflection)
    db.commit()
    db.refresh(reflection)
    return reflection


# Serve the frontend (mounted last so /api routes take priority)
app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")
