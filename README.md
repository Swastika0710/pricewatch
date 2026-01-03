# PriceWatch

PriceWatch is a simple price tracking + deal scoring project.

It scrapes product prices, stores price history in SQLite, and exposes results through a FastAPI API.

## What’s inside
- `products.yaml` — product URLs + how to extract the price (CSS selector or JSON‑LD).
- `scrape.py` — robots.txt check, HTML fetch, and price parsing.
- `db.py` — SQLite schema and helper functions.
- `model.py` — deal scoring using Prophet (needs enough history points).
- `api.py` — FastAPI app with endpoints to view products and scores.
- `requirements.txt` — dependencies.

## Setup (Windows)
### 1) Create + activate virtual environment
```bat
python -m venv .venv
.venv\Scripts\activate
