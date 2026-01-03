# api.py
import os
from fastapi import FastAPI, HTTPException
from dotenv import load_dotenv

import db
from model import history_to_prophet_df, score_deal

load_dotenv()
DB_PATH = os.environ.get("DB_PATH", "prices.db")

app = FastAPI(title="PriceWatch API")

@app.get("/products")
def products():
    con = db.connect(DB_PATH)
    rows = db.fetch_products(con)
    con.close()
    return [dict(r) for r in rows]

@app.get("/products/{product_id}/latest")
def latest(product_id: int):
    con = db.connect(DB_PATH)
    row = db.fetch_latest_price(con, product_id)
    con.close()
    if not row:
        raise HTTPException(status_code=404, detail="No price data")
    return dict(row)

@app.get("/products/{product_id}/score")
def score(product_id: int):
    con = db.connect(DB_PATH)
    latest_row = db.fetch_latest_price(con, product_id)
    hist_rows = db.fetch_price_history(con, product_id)
    con.close()
    if not latest_row:
        raise HTTPException(status_code=404, detail="No price data")
    hist_df = history_to_prophet_df(hist_rows)
    result = score_deal(hist_df, float(latest_row["price"]))
    return {"latest": dict(latest_row), "deal": result.__dict__}
