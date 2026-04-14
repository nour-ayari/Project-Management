from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import create_db_and_tables
from app.routes import samples, upload

app = FastAPI(title="Smart BioSample AI - Sprint 1")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup() -> None:
    create_db_and_tables()


@app.get("/")
def root():
    return {"message": "Smart BioSample AI Sprint 1 API"}


app.include_router(upload.router, prefix="/upload")
app.include_router(samples.router, prefix="/samples")
