<div align="center">

# 🃏 Card Price Comparison Engine

**Find the same collectible card cheaper — in another language.**

*A FastAPI service that ingests live listings from the eBay Browse API, normalizes messy titles into structured data, and computes cross-language price savings on collectible trading cards.*

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0-D71F00?logo=sqlalchemy&logoColor=white)](https://www.sqlalchemy.org/)
[![React](https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=black)](https://react.dev/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](#-license)
[![Status](https://img.shields.io/badge/Status-Phase%201%20MVP-brightgreen)](#-roadmap)

</div>

---

## 📖 Overview

Collectible cards (Pokémon, Magic: The Gathering, Yu-Gi-Oh!, etc.) are printed in many languages, and the **same card can cost significantly less in one language than another**. This engine automates the hunt.

**What it does end-to-end:**

1. **Ingests** live listings from the eBay Browse API (or seeded demo data).
2. **Normalizes** raw listing titles into clean fields — language, condition, price, currency.
3. **Compares** prices across languages and computes the % savings between the cheapest and most expensive options.
4. **Exposes** everything through a clean REST API, plus a lightweight React UI for instant demos.

---

## ✨ Features

- 🔌 **Live eBay integration** — OAuth 2.0 client-credentials flow with cached tokens
- 🧠 **Smart normalization** — language detection (incl. Japanese CJK ranges), condition parsing, price standardization
- 💰 **Comparison engine** — cheapest option per language + total savings percentage
- 🗄️ **Database-backed** — SQLite for local dev, PostgreSQL-ready for production (single `.env` change)
- 🎮 **Demo mode** — try the full pipeline without any API keys
- 🖥️ **Bundled React UI** — served at `/ui`, zero build step required
- 📚 **Interactive API docs** — auto-generated Swagger UI at `/docs`
- 🔐 **Secrets-safe** — env-based configuration, nothing hard-coded

---

## 🏗️ Architecture

```
                ┌────────────────────────────┐
                │      React Frontend        │  (served at /ui)
                │      frontend/index.html   │
                └─────────────┬──────────────┘
                              │  fetch()
                ┌─────────────▼──────────────┐
                │        FastAPI App         │
                │        app/main.py         │
                │   /health  /ingest         │
                │   /search  /compare        │
                │   /demo-seed               │
                └──┬─────────┬─────────────┬─┘
                   │         │             │
      ┌────────────▼─┐  ┌────▼─────────┐   │
      │ eBay Client  │  │ Normalizer   │   │
      │ (OAuth +     │  │ language,    │   │
      │  Browse API) │  │ condition    │   │
      └──────────────┘  └──────────────┘   │
                                           │
                              ┌────────────▼──────────┐
                              │  Comparison Engine    │
                              │  cheapest + savings   │
                              └────────────┬──────────┘
                                           │
                              ┌────────────▼──────────┐
                              │  SQLAlchemy ORM       │
                              │  SQLite / PostgreSQL  │
                              └───────────────────────┘
```

**Design choice — why we don't call eBay on every user search:** `/ingest` pulls and stores listings; `/search` and `/compare` read from the local database. This keeps latency low and avoids eBay rate limits.

---

## 🧰 Tech Stack

| Layer | Technology |
|-------|-----------|
| API framework | FastAPI + Uvicorn |
| ORM / DB access | SQLAlchemy 2.0 |
| Database | SQLite (dev) / PostgreSQL (prod) |
| HTTP client | httpx |
| Config / secrets | pydantic-settings |
| External API | eBay Browse API (OAuth 2.0) |
| Frontend | React 18 (CDN) + Babel standalone |

---

## 🚀 Quick Start

### Prerequisites
- Python **3.10+**
- Git

### Installation

```powershell
# Clone the repository
git clone https://github.com/TuskFrihida/Card-Price-Comparison-Engine.git
cd Card-Price-Comparison-Engine

# Create and activate a virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Create your local .env from the template
copy .env.example .env
```

### Run the server

```powershell
uvicorn app.main:app --reload
```

Then open:
- **Web UI** → http://127.0.0.1:8000/ui/
- **Interactive API docs** → http://127.0.0.1:8000/docs

---

## 🎯 Try it in 30 seconds (no eBay keys needed)

```bash
# 1. Seed demo Charizard listings across languages
curl -X POST http://127.0.0.1:8000/demo-seed

# 2. See the cheapest option and how much you save
curl "http://127.0.0.1:8000/compare?card=charizard"
```

Or just open the UI and click **Load demo data**.

---

## 🔑 Using real eBay data

1. Create a free eBay Developer account at [developer.ebay.com](https://developer.ebay.com).
2. Under **Your Account → Application Keys**, copy your **App ID (Client ID)** and **Cert ID (Client Secret)** from the **Production** environment.
3. Paste them into `.env`:

```env
EBAY_CLIENT_ID=your-ebay-app-id-here
EBAY_CLIENT_SECRET=your-ebay-cert-id-here
EBAY_ENV=production
EBAY_MARKETPLACE=EBAY_US
```

4. Restart the server and:

```bash
curl -X POST "http://127.0.0.1:8000/ingest?query=charizard&limit=50"
curl "http://127.0.0.1:8000/compare?card=charizard"
```

---

## 📡 API Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET`  | `/health`     | Server status and whether eBay keys are configured |
| `POST` | `/ingest`     | Pull live eBay listings for a query and store them |
| `POST` | `/demo-seed`  | Insert sample listings (no API keys required) |
| `GET`  | `/search`     | Return every stored listing for a card |
| `GET`  | `/compare`    | Cheapest option per language + savings % (headline feature) |

### Example `/compare` response

```json
{
  "found": true,
  "cheapest": {
    "language": "Japanese",
    "price": 110.0,
    "currency": "USD",
    "source": "eBay"
  },
  "savings_percent": 45.0,
  "recommendation": "Cheapest is the Japanese version at 110.0 USD on eBay. You save 45.0% vs the English version (200.0 USD).",
  "options": [ /* full list sorted cheapest-first */ ]
}
```

---

## 🗂️ Project Structure

```
Card-Price-Comparison-Engine/
├── app/
│   ├── main.py           # FastAPI app + endpoints
│   ├── config.py         # Settings loaded from .env
│   ├── database.py       # SQLAlchemy engine + session
│   ├── models.py         # Listing table (ORM)
│   ├── ebay_client.py    # OAuth + Browse API calls
│   ├── normalize.py      # Title → clean fields
│   ├── comparison.py     # Cheapest + savings logic
│   └── seed.py           # Demo data
├── frontend/
│   └── index.html        # React UI (served at /ui)
├── .env.example          # Template for local config
├── .gitignore
├── requirements.txt
└── README.md
```

---

## 🐘 Production deployment (PostgreSQL)

Only one line changes:

```env
DATABASE_URL=postgresql+psycopg2://user:password@host:5432/cardprices
```

SQLAlchemy handles the dialect switch. The `psycopg2-binary` driver is already in `requirements.txt`.

---

## 🗺️ Roadmap

| Phase | Scope | Status |
|-------|-------|:------:|
| **Phase 1** | eBay ingest, normalization, cross-language comparison, MVP UI | ✅ Done |
| **Phase 2** | Canonical card catalog (set + card number matching) | 🔜 Planned |
| **Phase 3** | Cross-language card matching engine + additional data sources (TCGplayer, Cardmarket) | 🔜 Planned |
| **Phase 4** | Sold-price history (eBay Marketplace Insights), price trend charts | 🔮 Future |

---

## ⚠️ Honest limitations (Phase 1)

- eBay Browse returns **active asking prices**, not confirmed sold prices. Real sold-price history requires eBay's Marketplace Insights API (special approval).
- Language detection is a keyword heuristic. A robust cross-language card-matching engine is scheduled for Phase 3.
- The `card_name` field currently equals the search term — a canonical catalog with set/number identity is in Phase 2.

---

## 🤝 Contributing

Contributions are welcome. To propose a change:

1. Fork the repo
2. Create a feature branch: `git checkout -b feat/your-feature`
3. Commit with clear messages (Conventional Commits appreciated)
4. Open a Pull Request

---

## 📜 License

Released under the [MIT License](LICENSE).

---

<div align="center">

**Built with FastAPI, SQLAlchemy, and a lot of trading-card curiosity.**

</div>
