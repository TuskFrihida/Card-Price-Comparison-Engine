"""
Demo data.

This lets you SEE the system working before you have eBay keys, and gives you
something to show the client. It inserts a few fake Charizard listings in
different languages so /search and /compare return real-looking results.

Run it via the POST /demo-seed endpoint.
"""
from app.models import Listing
from app.normalize import normalize_listing

# Pretend listings, as if they came from eBay.
DEMO_RAW_LISTINGS = [
    ("Charizard Base Set Holo 4/102 PSA 9 English Near Mint", 200.00, "USD"),
    ("Charizard Japanese Base Set Holo Near Mint", 110.00, "USD"),
    ("Charizard German Base Set Holo Lightly Played", 150.00, "USD"),
    ("Charizard French Base Set Holo", 165.00, "USD"),
    ("Charizard English Base Set Holo Heavily Played", 130.00, "USD"),
]


def seed_demo_data(db) -> int:
    """Insert demo listings. Returns how many were added."""
    count = 0
    for raw_title, price, currency in DEMO_RAW_LISTINGS:
        clean = normalize_listing(
            raw_title=raw_title,
            search_term="charizard",
            price=price,
            currency=currency,
            source="DemoData",
            url="https://example.com/demo",
        )
        db.add(Listing(**clean))
        count += 1
    db.commit()
    return count
