"""
Comparison engine.

This is the "brain" that turns a pile of listings into the answer the client
actually wants: "the cheapest place to buy, and how much you save."

For the MVP we group listings by LANGUAGE and find the cheapest option in each,
then compare the overall cheapest vs the most expensive to show potential savings.
"""
from app.models import Listing


def build_comparison(listings: list[Listing]) -> dict:
    """
    Given listings for one card, return a structured comparison.
    """
    if not listings:
        return {"found": False, "message": "No listings found for this card."}

    # Find the single cheapest listing in each language group.
    cheapest_by_language: dict[str, Listing] = {}
    for listing in listings:
        current = cheapest_by_language.get(listing.language)
        if current is None or listing.price < current.price:
            cheapest_by_language[listing.language] = listing

    # Turn each into a plain dict and sort cheapest first.
    options = []
    for language, listing in cheapest_by_language.items():
        options.append({
            "language": language,
            "price": round(listing.price, 2),
            "currency": listing.currency,
            "condition": listing.condition,
            "source": listing.source,
            "url": listing.url,
            "title": listing.raw_title,
        })
    options.sort(key=lambda o: o["price"])

    cheapest = options[0]
    most_expensive = options[-1]

    # Savings = how much you save buying the cheapest vs the most expensive.
    savings_percent = 0.0
    if most_expensive["price"] > 0 and len(options) > 1:
        diff = most_expensive["price"] - cheapest["price"]
        savings_percent = round(diff / most_expensive["price"] * 100, 1)

    recommendation = (
        f"Cheapest is the {cheapest['language']} version at "
        f"{cheapest['price']} {cheapest['currency']} on {cheapest['source']}."
    )
    if savings_percent > 0:
        recommendation += (
            f" You save {savings_percent}% vs the {most_expensive['language']}"
            f" version ({most_expensive['price']} {most_expensive['currency']})."
        )

    return {
        "found": True,
        "cheapest": cheapest,
        "savings_percent": savings_percent,
        "recommendation": recommendation,
        "options": options,
    }
