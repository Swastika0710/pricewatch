# db.py
import sqlite3
from typing import Optional, Any, Iterable

SCHEMA_SQL = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS products (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL,
  url TEXT NOT NULL UNIQUE,
  currency TEXT NOT NULL,
  price_css TEXT,
  price_jsonld INTEGER DEFAULT 0,
  created_utc TEXT DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now'))
);

CREATE TABLE IF NOT EXISTS prices (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  product_id INTEGER NOT NULL,
  ts_utc TEXT NOT NULL,
  price REAL NOT NULL,
  FOREIGN KEY(product_id) REFERENCES products(id)
);

CREATE INDEX IF NOT EXISTS idx_prices_product_ts ON prices(product_id, ts_utc);
"""

def connect(db_path: str) -> sqlite3.Connection:
    con = sqlite3.connect(db_path)
    con.row_factory = sqlite3.Row
    return con

def init_db(con: sqlite3.Connection) -> None:
    con.executescript(SCHEMA_SQL)
    con.commit()

def upsert_product(con: sqlite3.Connection, *, name: str, url: str, currency: str,
                   price_css: Optional[str], price_jsonld: bool) -> int:
    con.execute(
        "INSERT OR IGNORE INTO products(name,url,currency,price_css,price_jsonld) VALUES (?,?,?,?,?)",
        (name, url, currency, price_css, int(bool(price_jsonld)))
    )
    con.execute(
        "UPDATE products SET name=?, currency=?, price_css=?, price_jsonld=? WHERE url=?",
        (name, currency, price_css, int(bool(price_jsonld)), url)
    )
    con.commit()
    row = con.execute("SELECT id FROM products WHERE url=?", (url,)).fetchone()
    return int(row["id"])

def insert_price(con: sqlite3.Connection, *, product_id: int, ts_utc: str, price: float) -> None:
    con.execute(
        "INSERT INTO prices(product_id, ts_utc, price) VALUES (?,?,?)",
        (product_id, ts_utc, float(price))
    )
    con.commit()

def fetch_products(con: sqlite3.Connection) -> list[sqlite3.Row]:
    return list(con.execute("SELECT * FROM products ORDER BY id ASC"))

def fetch_price_history(con: sqlite3.Connection, product_id: int) -> list[sqlite3.Row]:
    return list(con.execute(
        "SELECT ts_utc, price FROM prices WHERE product_id=? ORDER BY ts_utc ASC",
        (product_id,)
    ))

def fetch_latest_price(con: sqlite3.Connection, product_id: int) -> Optional[sqlite3.Row]:
    return con.execute(
        "SELECT ts_utc, price FROM prices WHERE product_id=? ORDER BY ts_utc DESC LIMIT 1",
        (product_id,)
    ).fetchone()
