"""
Normalization layer.

Different sources describe the same card in totally different ways. This module
turns a messy listing title into clean, comparable fields.

This is a SIMPLE first version. In Phase 2/3 this grows into the real
"matching engine" (canonical card catalog + cross-language name mapping).
For the MVP, simple keyword rules are enough to prove the concept.
"""
import re

# Words that hint at the card's language. We check the title for these.
LANGUAGE_HINTS = {
    "Japanese": ["japanese", "japan", "jp", "jpn"],
    "Korean": ["korean", "korea", "kr"],
    "Chinese": ["chinese", "china", "cn"],
    "German": ["german", "deutsch", "de"],
    "French": ["french", "francais", "fr"],
    "Italian": ["italian", "italiano", "it"],
    "Spanish": ["spanish", "espanol", "es"],
}

# Common condition phrases, mapped to a clean label.
CONDITION_HINTS = {
    "Near Mint": ["near mint", "nm", "mint"],
    "Lightly Played": ["lightly played", "lp", "light play"],
    "Moderately Played": ["moderately played", "mp"],
    "Heavily Played": ["heavily played", "hp"],
    "Damaged": ["damaged", "poor"],
}


def detect_language(title: str) -> str:
    """Guess the language from the title. Defaults to English."""
    lowered = title.lower()

    # If the title contains actual Japanese characters, it's Japanese.
    if re.search(r"[\u3040-\u30ff\u4e00-\u9fff]", title):
        return "Japanese"

    for language, hints in LANGUAGE_HINTS.items():
        for hint in hints:
            # \b means "word boundary" so "jp" won't match inside "jumper".
            if re.search(rf"\b{re.escape(hint)}\b", lowered):
                return language

    # No hint found -> assume English (the most common default on eBay US).
    return "English"


def detect_condition(title: str) -> str:
    """Guess the card condition from the title. Defaults to 'Unknown'."""
    lowered = title.lower()
    for condition, hints in CONDITION_HINTS.items():
        for hint in hints:
            if hint in lowered:
                return condition
    return "Unknown"


def extract_card_name(title: str, search_term: str) -> str:
    """
    Very simple: we use the search term the user typed as the card name.
    Because we searched eBay for "charizard", every result is a charizard.
    A real catalog (later) would identify the exact set/number too.
    """
    return search_term.strip().lower()


def normalize_listing(raw_title: str, search_term: str, price: float,
                      currency: str, source: str, url: str) -> dict:
    """
    Turn one raw listing into a clean dictionary that matches our Listing table.
    This is the single function the ingestion code calls per item.
    """
    return {
        "raw_title": raw_title,
        "card_name": extract_card_name(raw_title, search_term),
        "language": detect_language(raw_title),
        "condition": detect_condition(raw_title),
        "price": float(price),
        "currency": currency or "USD",
        "source": source,
        "url": url,
    }
