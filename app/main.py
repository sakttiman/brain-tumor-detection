import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.database import connect_db, close_db
from app.ml.predict import load_model
from app.routes import auth, doctor, patient

logging.basicConfig(level=logging.INFO, format="%(levelname)s  %(name)s  %(message)s")
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Connecting to MongoDB…")
    await connect_db()
    logger.info("MongoDB connected")

    logger.info("Loading ML model from %s…", settings.model_path)
    load_model(settings.model_path)
    logger.info("ML model ready")

    yield

    logger.info("Shutting down…")
    await close_db()


app = FastAPI(
    title="BrainScan AI",
    description="Brain Tumor Detection Platform",
    version="2.0.0",
    lifespan=lifespan,
    docs_url="/api/docs",
    redoc_url="/api/redoc",
)

app.mount("/static", StaticFiles(directory="app/static"), name="static")

app.include_router(auth.router)
app.include_router(doctor.router)
app.include_router(patient.router)


@app.exception_handler(307)
async def redirect_307(request: Request, exc):
    location = exc.headers.get("Location", "/login")
    return RedirectResponse(url=location, status_code=302)
