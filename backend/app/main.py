from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import Base, SessionLocal, engine, get_db
from app.core.id_generator import seed_counters
import app.models  # noqa: F401  (registers all tables)
from app.routers import admin, auth, customer, seller


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Runs once at startup: create missing tables, seed the ID counters
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        seed_counters(db)
    yield


app = FastAPI(title=settings.app_name, lifespan=lifespan)

# CORS: lets the React app (port 5173) call this API (port 8000)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_url],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(auth.router)
app.include_router(admin.router)
app.include_router(seller.router)
app.include_router(customer.router)

# Serve product images from the local uploads/ folder
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)
app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")


@app.get("/api/health")
def health(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    return {"status": "ok", "app": settings.app_name}