from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import os

from database import db, create_document, get_documents
from schemas import Provider, Testimonial, CoupleInquiry, User

app = FastAPI(title="ELOYA API", version="1.0.0")

# CORS
frontend_url = os.getenv("FRONTEND_URL", "*")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[frontend_url, "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {"message": "ELOYA API is running", "version": "1.0.0"}

@app.get("/test")
def test_db():
    try:
        collections = db.list_collection_names() if db else []
        return {
            "backend": "ok",
            "database": "ok" if db is not None else "not_configured",
            "database_url": bool(os.getenv("DATABASE_URL")),
            "database_name": os.getenv("DATABASE_NAME"),
            "connection_status": "connected" if db is not None else "missing_env",
            "collections": collections,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# -------- Content seed (optional lightweight) --------
class SeedResponse(BaseModel):
    providers: int
    testimonials: int

@app.post("/seed", response_model=SeedResponse)
def seed_content():
    """Insert a few demo providers and testimonials for the UI."""
    providers_data = [
        {"name": "Lune & Rose", "category": "wedding planner", "city": "Paris", "min_budget": 1500, "max_budget": 6000, "photo_url": "https://images.unsplash.com/photo-1522673607200-164d1b6ce486?q=80&w=1200&auto=format&fit=crop", "tags": ["élégant", "moderne"]},
        {"name": "Atelier Lumière", "category": "photographe & vidéaste", "city": "Boulogne", "min_budget": 1200, "max_budget": 4000, "photo_url": "https://images.unsplash.com/photo-1519741497674-611481863552?q=80&w=1200&auto=format&fit=crop", "tags": ["lumière douce", "émotion"]},
        {"name": "Studio Harmonie", "category": "dj & animation", "city": "Montreuil", "min_budget": 800, "max_budget": 2500, "photo_url": "https://images.unsplash.com/photo-1507878866276-a947ef722fee?q=80&w=1200&auto=format&fit=crop", "tags": ["ambiance", "festif"]},
        {"name": "La Verrière d'Orsay", "category": "lieu de réception", "city": "Orsay", "min_budget": 3000, "max_budget": 12000, "photo_url": "https://images.unsplash.com/photo-1506744038136-46273834b3fb?q=80&w=1200&auto=format&fit=crop", "tags": ["verrière", "nature"]},
        {"name": "Maison Amande", "category": "traiteur", "city": "Versailles", "min_budget": 40, "max_budget": 180, "photo_url": "https://images.unsplash.com/photo-1466637574441-749b8f19452f?q=80&w=1200&auto=format&fit=crop", "tags": ["saisonnier", "raffiné"]},
    ]

    testimonials_data = [
        {"couple_names": "Emma & Lucas", "message": "Une expérience douce et simple. Nous avons trouvé notre photographe en 5 minutes.", "photo_url": "https://images.unsplash.com/photo-1517841905240-472988babdf9?q=80&w=200&auto=format&fit=crop", "city": "Paris"},
        {"couple_names": "Camille & Noa", "message": "Des prestataires vraiment alignés avec notre style.", "photo_url": "https://images.unsplash.com/photo-1527980965255-d3b416303d12?q=80&w=200&auto=format&fit=crop", "city": "Saint-Maur"}
    ]

    inserted_p = 0
    for p in providers_data:
        try:
            create_document("provider", Provider(**p))
            inserted_p += 1
        except Exception:
            pass

    inserted_t = 0
    for t in testimonials_data:
        try:
            create_document("testimonial", Testimonial(**t))
            inserted_t += 1
        except Exception:
            pass

    return SeedResponse(providers=inserted_p, testimonials=inserted_t)

# -------- Matching (mocked scoring visual) --------
class MatchRequest(CoupleInquiry):
    pass

class ProviderMatch(BaseModel):
    name: str
    category: str
    city: Optional[str] = None
    photo_url: Optional[str] = None
    score: int

class MatchResponse(BaseModel):
    results: List[ProviderMatch]

@app.post("/match", response_model=MatchResponse)
def match_providers(payload: MatchRequest):
    """Very simple demo: rank providers by naive score based on budget + category + tags."""
    providers = get_documents("provider") if db else []

    def compute_score(p: dict) -> int:
        score = 50
        if payload.budget and p.get("min_budget") and p.get("max_budget"):
            if p["min_budget"] <= payload.budget <= (p["max_budget"] if isinstance(p["max_budget"], (int, float)) else 10**9):
                score += 25
        if payload.categories:
            if p.get("category", "").lower() in [c.lower() for c in payload.categories]:
                score += 15
        if payload.style and any(tag in (payload.style or "").lower() for tag in [t.lower() for t in p.get("tags", [])]):
            score += 10
        return min(100, score)

    ranked = sorted([
        ProviderMatch(
            name=p.get("name"),
            category=p.get("category"),
            city=p.get("city"),
            photo_url=p.get("photo_url"),
            score=compute_score(p)
        ) for p in providers
    ], key=lambda x: x.score, reverse=True)[:3]

    return MatchResponse(results=ranked)

# -------- Simple auth placeholders --------
class LoginPayload(BaseModel):
    role: str
    email: str
    password: str

@app.post("/login")
def login(payload: LoginPayload):
    # Demo only (no hashing or real auth)
    return {"message": "connected", "role": payload.role, "email": payload.email}
