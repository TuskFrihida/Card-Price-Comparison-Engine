"""
The FastAPI application: defines the API endpoints the frontend will call.

Endpoints:
  GET  /health        -> quick check that the server is alive
  POST /ingest        -> pull live listings from eBay and store them
  POST /demo-seed     -> insert demo data (works without eBay keys)
  GET  /search        -> list stored listings for a card
  GET  /compare       -> the headline feature: cheapest + savings

Design note: /search and /compare read from OUR database, not eBay live.
We fill the database with /ingest (or /demo-seed). This keeps the app fast
and avoids hitting eBay's rate limits on every user search.
"""
import os

from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db
from app.config import settings
from app.models import Listing
from app.normalize import normalize_listing
from app.comparison import build_comparison
from app.seed import seed_demo_data
from app import ebay_client

# Create the database tables on startup if they don't exist yet.
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Card Price Comparison Engine - MVP", version="0.1.0")

# CORS lets a browser frontend (even on a different address) call this API.
# For a public production app you'd lock this down to your real domain.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health():
    """Confirms the server runs and tells you if eBay keys are configured."""
    return {
        "status": "ok",
        "ebay_configured": settings.ebay_is_configured,
        "database": settings.database_url,
    }


@app.post("/ingest")
def ingest(
    query: str = Query(..., description="Card to search eBay for, e.g. 'charizard'"),
    limit: int = Query(25, ge=1, le=200),
    db: Session = Depends(get_db),
):
    """
    Pull live listings from eBay for `query`, normalize them, and store them.
    """
    if not settings.ebay_is_configured:
        raise HTTPException(
            status_code=400,
            detail="eBay keys are not set. Add them to .env, or use POST /demo-seed to try the app.",
        )

    try:
        raw_items = ebay_client.search_items(query, limit=limit)
    except Exception as exc:  # surface a clean error to the caller
        raise HTTPException(status_code=502, detail=f"eBay request failed: {exc}")

    stored = 0
    for item in raw_items:
        clean = normalize_listing(
            raw_title=item["title"],
            search_term=query,
            price=item["price"],
            currency=item["currency"],
            source="eBay",
            url=item["url"],
        )
        db.add(Listing(**clean))
        stored += 1
    db.commit()

    return {"query": query, "items_stored": stored}


@app.post("/demo-seed")
def demo_seed(db: Session = Depends(get_db)):
    """Insert demo listings so you can try the app without eBay keys."""
    added = seed_demo_data(db)
    return {"demo_listings_added": added}


@app.get("/search")
def search(
    card: str = Query(..., description="Card name, e.g. 'charizard'"),
    db: Session = Depends(get_db),
):
    """Return every stored listing for a card (raw data view)."""
    listings = (
        db.query(Listing)
        .filter(Listing.card_name == card.strip().lower())
        .order_by(Listing.price.asc())
        .all()
    )
    return {
        "card": card,
        "count": len(listings),
        "listings": [
            {
                "language": l.language,
                "price": l.price,
                "currency": l.currency,
                "condition": l.condition,
                "source": l.source,
                "title": l.raw_title,
                "url": l.url,
            }
            for l in listings
        ],
    }


@app.get("/compare")
def compare(
    card: str = Query(..., description="Card name, e.g. 'charizard'"),
    db: Session = Depends(get_db),
):
    """The headline feature: cheapest option per language + savings."""
    listings = (
        db.query(Listing)
        .filter(Listing.card_name == card.strip().lower())
        .all()
    )
    return build_comparison(listings)


# Serve the simple web frontend (the "frontend" folder) at /ui
# Visit http://127.0.0.1:8000/ui/ after starting the server.
_frontend_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend")
if os.path.isdir(_frontend_dir):
    app.mount("/ui", StaticFiles(directory=_frontend_dir, html=True), name="ui")
