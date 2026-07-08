"""
eBay API client.

Two jobs:
  1. Get an OAuth access token (so eBay trusts our requests).
  2. Call the Browse API to search for item listings.

We use the "client credentials" grant: our app authenticates as ITSELF.
No user login/popup is needed because we only read public listings.
"""
import base64
import time

import httpx

from app.config import settings

# The OAuth scope (permission level) needed for the Browse API.
EBAY_SCOPE = "https://api.ebay.com/oauth/api_scope"

# We cache the token in memory so we don't ask eBay for a new one every call.
_token_cache = {"access_token": None, "expires_at": 0.0}


def _get_access_token() -> str:
    """
    Get a valid OAuth token, reusing the cached one until it's about to expire.
    """
    now = time.time()
    if _token_cache["access_token"] and now < _token_cache["expires_at"]:
        return _token_cache["access_token"]

    # eBay wants the credentials as "client_id:client_secret" base64-encoded.
    creds = f"{settings.ebay_client_id}:{settings.ebay_client_secret}"
    encoded = base64.b64encode(creds.encode()).decode()

    headers = {
        "Content-Type": "application/x-www-form-urlencoded",
        "Authorization": f"Basic {encoded}",
    }
    data = {
        "grant_type": "client_credentials",
        "scope": EBAY_SCOPE,
    }

    response = httpx.post(settings.ebay_oauth_url, headers=headers, data=data,
                          timeout=30)
    response.raise_for_status()  # raise a clear error if eBay rejected us
    payload = response.json()

    token = payload["access_token"]
    # expires_in is in seconds. Subtract 60s as a safety margin.
    _token_cache["access_token"] = token
    _token_cache["expires_at"] = now + payload.get("expires_in", 7200) - 60
    return token


def search_items(query: str, limit: int = 25) -> list[dict]:
    """
    Search eBay active listings for `query` (e.g. "charizard").
    Returns a list of simple dicts: {title, price, currency, url}.

    We only keep the fields we care about and hand them to the normalizer.
    """
    token = _get_access_token()
    headers = {
        "Authorization": f"Bearer {token}",
        "X-EBAY-C-MARKETPLACE-ID": settings.ebay_marketplace,
        "Content-Type": "application/json",
    }
    params = {"q": query, "limit": str(limit)}

    response = httpx.get(settings.ebay_browse_url, headers=headers,
                         params=params, timeout=30)
    response.raise_for_status()
    data = response.json()

    results = []
    for item in data.get("itemSummaries", []):
        price_info = item.get("price", {})
        try:
            price = float(price_info.get("value"))
        except (TypeError, ValueError):
            # Skip items without a clean price (e.g. some auctions).
            continue

        results.append({
            "title": item.get("title", ""),
            "price": price,
            "currency": price_info.get("currency", "USD"),
            "url": item.get("itemWebUrl", ""),
        })
    return results
