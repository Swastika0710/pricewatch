# load_products.py
import os
import db

DB_PATH = os.environ.get("DB_PATH", "prices.db")

items = [
    ("boots_maybelline_fit_me",
     "https://www.boots.com/maybelline-fit-me-matte-and-poreless-foundation-10213975",
     "GBP", None, True),

    ("boots_beauty_drop_box",
     "https://www.boots.com/boots-the-beauty-drop-beauty-box-10371501",
     "GBP", None, True),

    ("hm_5_pack_socks",
     "https://www2.hm.com/en_gb/productpage.1197409011.html",
     "GBP", "span[data-testid='price-value'], .price-value", False),

    ("hm_knitted_jumper",
     "https://www2.hm.com/en_gb/productpage.0983240054.html",
     "GBP", "span[data-testid='price-value'], .price-value", False),
]

con = db.connect(DB_PATH)
db.init_db(con)

for name, url, currency, css, jsonld in items:
    pid = db.upsert_product(
        con,
        name=name,
        url=url,
        currency=currency,
        price_css=css,
        price_jsonld=jsonld
    )
    print("Upserted:", pid, name)

con.close()
print("Done. DB:", DB_PATH)
