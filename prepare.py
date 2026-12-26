# prepare.py – DATA PREPARATION: Kaggle CSV -> cleaning in pandas -> SQLite database.
# Run from the project root:  python prepare.py
# Every step writes to app.log how many rows it removed.
import logging
import sqlite3
import sys
from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
CSV_FILE = BASE_DIR / "data" / "Sample - Superstore.csv"
DB_FILE = BASE_DIR / "db" / "superstore.db"
LOG_FILE = BASE_DIR / "app.log"

LOG_FORMAT = "%(asctime)s | %(name)s | %(levelname)s | %(message)s"
log = logging.getLogger("prepare")

# Two tables: orders (order lines) and customers (customer directory).
SCHEMA = """
CREATE TABLE customers (
    customer_id   TEXT PRIMARY KEY,
    customer_name TEXT NOT NULL,
    segment       TEXT NOT NULL
);

CREATE TABLE orders (
    row_id        INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id      TEXT NOT NULL,
    order_date    TEXT NOT NULL,                 -- 'YYYY-MM-DD'
    ship_date     TEXT,
    ship_mode     TEXT,
    customer_id   TEXT NOT NULL,
    city          TEXT,
    state         TEXT,
    postal_code   TEXT,
    region        TEXT NOT NULL,
    product_id    TEXT,
    category      TEXT NOT NULL,
    sub_category  TEXT NOT NULL,
    product_name  TEXT,
    sales         REAL NOT NULL CHECK (sales > 0),
    quantity      INTEGER NOT NULL CHECK (quantity > 0),
    discount      REAL NOT NULL CHECK (discount BETWEEN 0 AND 1),
    profit        REAL,                          -- may be empty for orders added in the app
    order_month   TEXT NOT NULL,                 -- derived: 'YYYY-MM'
    discount_band TEXT NOT NULL,                 -- derived: discount level code
    margin_pct    REAL,                          -- derived: profit / sales, %
    source        TEXT NOT NULL DEFAULT 'kaggle',-- 'kaggle' or 'user'
    FOREIGN KEY (customer_id) REFERENCES customers (customer_id)
);
"""

# Discount bands are stored as language-neutral codes; the UI translates them.
DISCOUNT_BANDS = ["none", "0-20", "21-40", "40+"]


def discount_band(discount):
    """Discount level for analytics: 0 -> 'none', up to 0.2 -> '0-20', ..."""
    if discount == 0:
        return "none"
    elif discount <= 0.2:                     # discount is a share of 1: 0.2 = 20 %
        return "0-20"
    elif discount <= 0.4:
        return "21-40"
    else:
        return "40+"


def drop_and_log(df, bad, what):
    """Drops rows where bad == True and logs how many were removed."""
    removed = int(bad.sum())
    log.info("%s: removed %s rows", what, removed)
    return df[~bad]


def main():
    # 1. FILE. No CSV -> a clear message instead of a traceback
    if not CSV_FILE.exists():
        log.error("File not found: %s", CSV_FILE)
        print(f"{CSV_FILE.name} not found. Download the Superstore dataset from Kaggle into data/.")
        sys.exit(1)

    df = pd.read_csv(CSV_FILE, encoding="latin-1")       # not UTF-8: contains characters like «ö»
    log.info("Read rows: %s, columns: %s", len(df), len(df.columns))

    # 2. COLUMN NAMES: "Sub-Category" -> "sub_category"
    df.columns = df.columns.str.lower().str.replace(" ", "_").str.replace("-", "_")

    # 3. TYPES: dates from 'M/D/YYYY' text, numbers from text; anything unparsable -> missing
    df["order_date"] = pd.to_datetime(df["order_date"], format="%m/%d/%Y", errors="coerce")
    df["ship_date"] = pd.to_datetime(df["ship_date"], format="%m/%d/%Y", errors="coerce")
    for column in ["sales", "quantity", "discount", "profit"]:
        df[column] = pd.to_numeric(df[column], errors="coerce")

    # 4. MISSING VALUES in required columns
    required = ["order_date", "customer_id", "sales", "quantity", "discount"]
    df = drop_and_log(df, df[required].isna().any(axis=1), "Missing values")

    # 5. IMPOSSIBLE VALUES
    impossible = (df["sales"] <= 0) | (df["quantity"] <= 0) | (df["discount"] < 0) | (df["discount"] > 1)
    df = drop_and_log(df, impossible, "Impossible values")

    # 6. DUPLICATES: row_id differs on every row, so compare without it
    df = drop_and_log(df, df.drop(columns="row_id").duplicated(), "Duplicates")

    # 7. CLEAN-UP: a single country everywhere; postal codes were read as numbers and lost zeros
    log.info("Column country has one value (%s) – dropping it", df["country"].iloc[0])
    df = df.drop(columns="country")
    df["postal_code"] = df["postal_code"].astype(str).str.zfill(5)   # 1040 -> '01040'

    # 8. DERIVED COLUMNS
    df["order_month"] = df["order_date"].dt.strftime("%Y-%m")
    df["discount_band"] = df["discount"].apply(discount_band)
    df["margin_pct"] = (df["profit"] / df["sales"] * 100).round(1)
    df["source"] = "kaggle"

    # SQLite stores dates as 'YYYY-MM-DD' text
    df["order_date"] = df["order_date"].dt.strftime("%Y-%m-%d")
    df["ship_date"] = df["ship_date"].dt.strftime("%Y-%m-%d")

    # 9. TWO TABLES: each customer once; orders keep only customer_id
    customers = df[["customer_id", "customer_name", "segment"]].drop_duplicates("customer_id")
    orders = df.drop(columns=["customer_name", "segment"])

    # 10. DATABASE: rebuilt from scratch every time
    DB_FILE.parent.mkdir(exist_ok=True)
    try:
        DB_FILE.unlink(missing_ok=True)
    except PermissionError:
        # Windows will not delete a file that another program keeps open
        log.error("Database %s is open in another program – cannot rebuild", DB_FILE.name)
        print("The database is open in another program. Close it (e.g. stop the API with Ctrl+C) and run again.")
        sys.exit(1)
    conn = sqlite3.connect(DB_FILE)
    try:
        conn.executescript(SCHEMA)
        customers.to_sql("customers", conn, if_exists="append", index=False)
        orders.to_sql("orders", conn, if_exists="append", index=False)
        conn.commit()
    finally:
        conn.close()

    log.info("Database ready: %s customers, %s order lines", len(customers), len(orders))
    print(f"Done: {DB_FILE.name} – {len(customers)} customers, {len(orders)} order lines. Details in app.log")


# Logging is configured only when the file is RUN (python prepare.py).
# api.py imports prepare for DB_FILE and discount_band – then this block does not run.
if __name__ == "__main__":
    logging.basicConfig(filename=LOG_FILE, encoding="utf-8", level=logging.INFO, format=LOG_FORMAT)
    main()
