"""
Database tables, described as Python classes.

For the MVP we keep it to ONE table: Listing.
A "listing" is a single card-for-sale that we pulled from a source (eBay).

Later phases will add a "canonical card catalog" table so we can match the
same card across languages and sources. For now, one flat table is enough.
"""
from datetime import datetime

from sqlalchemy import Column, Integer, String, Float, DateTime

from app.database import Base


class Listing(Base):
    __tablename__ = "listings"

    id = Column(Integer, primary_key=True, index=True)

    # The raw title exactly as the source gave it (e.g. eBay item title).
    raw_title = Column(String, nullable=False)

    # Our cleaned-up / normalized fields:
    card_name = Column(String, index=True)   # e.g. "charizard"
    language = Column(String, index=True)     # e.g. "English", "Japanese"
    condition = Column(String)                # e.g. "Near Mint", "Unknown"

    # Price info, normalized to numbers we can compare.
    price = Column(Float, nullable=False)
    currency = Column(String, default="USD")

    # Where it came from and a link back to it.
    source = Column(String, index=True)       # e.g. "eBay"
    url = Column(String)

    # When we stored it, so we can tell how fresh the data is.
    fetched_at = Column(DateTime, default=datetime.utcnow)
