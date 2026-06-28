"""
main.py
-------
Threadline API. Run with: uvicorn app.main:app --reload
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from pathlib import Path

from . import db
from .extractor import get_extractor

app = FastAPI(title="Threadline", description="A context layer for business requirements knowledge.")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

STATIC_DIR = Path(__file__).parent.parent / "static"


@app.on_event("startup")
def on_startup():
    db.init_db()


class IngestRequest(BaseModel):
    source_name: str
    text: str


@app.post("/api/ingest")
def ingest(payload: IngestRequest):
    if not payload.text.strip():
        raise HTTPException(status_code=400, detail="text must not be empty")
    extractor = get_extractor()
    result = extractor.extract(payload.text)
    card_id = db.insert_card(payload.source_name or "Untitled", payload.text, result)
    return {
        "id": card_id,
        "source_name": payload.source_name,
        "requirements": result.requirements,
        "action_items": result.action_items,
        "kpis": result.kpis,
        "stakeholders": result.stakeholders,
    }


@app.get("/api/cards")
def get_cards(q: str | None = None):
    return db.list_cards(search=q)


@app.delete("/api/cards/{card_id}")
def remove_card(card_id: int):
    db.delete_card(card_id)
    return {"status": "deleted", "id": card_id}


@app.get("/api/stats")
def stats():
    cards = db.list_cards()
    return {
        "total_cards": len(cards),
        "total_requirements": sum(len(c["requirements"]) for c in cards),
        "total_action_items": sum(len(c["action_items"]) for c in cards),
        "total_kpis": sum(len(c["kpis"]) for c in cards),
        "unique_stakeholders": len({s for c in cards for s in c["stakeholders"]}),
    }


# Serve the frontend
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/")
def root():
    return FileResponse(STATIC_DIR / "index.html")
