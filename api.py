# api.py – FastAPI: Superstore orders, analytics and the loss-risk model.
# First:  python prepare.py && python train_model.py
# Run:    python -m fastapi dev api.py   ->  http://127.0.0.1:8000/docs
import logging
import sqlite3
import time

import joblib
import pandas as pd
from fastapi import Depends, FastAPI, HTTPException, Query, Request
from fastapi.responses import JSONResponse

from models import Customer, LossIn, LossOut, Order, OrderIn, RiskStep
from prepare import DB_FILE, LOG_FILE, LOG_FORMAT, discount_band
from train_model import FEATURES, MODEL_FILE

# ---------- LOGGING: terminal + the same app.log as prepare.py ----------
console = logging.StreamHandler()
file_handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
# third-party libraries – WARNING and above only; our "api" logger – from INFO
logging.basicConfig(level=logging.WARNING, format=LOG_FORMAT, handlers=[console, file_handler])
log = logging.getLogger("api")
log.setLevel(logging.INFO)

api = FastAPI(
    title="Sales Rep Assistant – Superstore API",
    version="2.0",
    description="Superstore (Kaggle) orders, analytics for a field sales rep, and a loss-risk model.",
)


class DatabaseMissing(Exception):
    """No database: prepare.py has not been run."""


class ModelMissing(Exception):
    """No model file: train_model.py has not been run."""


# ---------- DATABASE CONNECTION: a new one per request ----------
def get_db():
    if not DB_FILE.exists():
        # without this check sqlite3.connect would silently create an empty database
        raise DatabaseMissing()
    conn = sqlite3.connect(DB_FILE, check_same_thread=False)
    conn.row_factory = sqlite3.Row            # row["sales"] instead of row[0]
    try:
        yield conn
    finally:
        conn.close()


def as_dicts(rows):
    """Database rows -> list of dicts (FastAPI returns them as JSON)."""
    return [dict(r) for r in rows]


# One SELECT for the list and for a single order: order line + customer name
ORDER_SELECT = """
    SELECT o.row_id, o.order_id, o.order_date, o.customer_id, c.customer_name,
           o.region, o.category, o.sub_category, o.sales, o.quantity, o.discount,
           o.profit, o.discount_band, o.margin_pct, o.source
    FROM orders o
    JOIN customers c ON c.customer_id = o.customer_id
"""


def find_order(db, row_id):
    """A single order. Not found -> 404."""
    row = db.execute(ORDER_SELECT + " WHERE o.row_id = ?", (row_id,)).fetchone()
    if row is None:
        log.warning("Order %s not found", row_id)
        raise HTTPException(status_code=404, detail="Order not found")
    return Order(**dict(row))


# ---------- REQUEST LOG AND ERROR HANDLING ----------
@api.middleware("http")
async def log_requests(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    ms = (time.perf_counter() - start) * 1000
    log.info("%s %s -> %s (%.1f ms)", request.method, request.url.path, response.status_code, ms)
    return response


@api.exception_handler(DatabaseMissing)
async def database_missing(request: Request, exc: DatabaseMissing):
    log.error("Database %s not found", DB_FILE)
    # 503 – service temporarily unavailable: the API runs, but has no data
    return JSONResponse(status_code=503, content={"detail": "No database: run python prepare.py"})


@api.exception_handler(ModelMissing)
async def model_missing(request: Request, exc: ModelMissing):
    log.error("Model %s not found", MODEL_FILE)
    return JSONResponse(status_code=503, content={"detail": "Model not trained: run python train_model.py"})


@api.exception_handler(Exception)
async def unhandled_error(request: Request, exc: Exception):
    log.exception("Error during %s %s", request.method, request.url.path)
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})


# ---------- SERVICE ----------
@api.get("/api/health", tags=["service"], summary="Is the API up")
def health():
    return {"status": "ok"}


# ---------- CUSTOMERS ----------
@api.get("/api/customers", tags=["customers"], summary="Customer directory")
def list_customers(db: sqlite3.Connection = Depends(get_db)) -> list[Customer]:
    rows = db.execute("SELECT * FROM customers ORDER BY customer_name").fetchall()
    return [Customer(**dict(r)) for r in rows]


# ---------- ORDERS ----------
@api.get("/api/orders", tags=["orders"], summary="Orders with filters")
def list_orders(
    region: str | None = Query(default=None, description="Central, East, South, West"),
    category: str | None = Query(default=None, description="Furniture, Office Supplies, Technology"),
    source: str | None = Query(default=None, description="kaggle or user"),
    limit: int = Query(default=50, ge=1, le=500, description="How many rows: 1…500"),
    db: sqlite3.Connection = Depends(get_db),
) -> list[Order]:
    # (? IS NULL OR ...) – filter not set -> condition is true for every row
    rows = db.execute(
        ORDER_SELECT + """
        WHERE (? IS NULL OR o.region = ?)
          AND (? IS NULL OR o.category = ?)
          AND (? IS NULL OR o.source = ?)
        ORDER BY o.order_date DESC, o.row_id DESC
        LIMIT ?""",
        (region, region, category, category, source, source, limit),
    ).fetchall()
    if not rows:
        log.info("Filter with no results: region=%s, category=%s, source=%s", region, category, source)
    return [Order(**dict(r)) for r in rows]


@api.get("/api/orders/{row_id}", tags=["orders"], summary="A single order")
def get_order(row_id: int, db: sqlite3.Connection = Depends(get_db)) -> Order:
    return find_order(db, row_id)


@api.post("/api/orders", status_code=201, tags=["orders"], summary="Add an order")
def create_order(data: OrderIn, db: sqlite3.Connection = Depends(get_db)) -> Order:
    customer = db.execute(
        "SELECT customer_id FROM customers WHERE customer_id = ?", (data.customer_id,)
    ).fetchone()
    if customer is None:
        log.warning("Order for unknown customer %s", data.customer_id)
        raise HTTPException(status_code=404, detail="Customer not found")

    # the same derived columns as in prepare.py – so the order shows up in analytics at once
    margin = round(data.profit / data.sales * 100, 1) if data.profit is not None else None
    # Number = the future row_id. AUTOINCREMENT never reuses a number, even after DELETE;
    # SQLite keeps the last issued number in the sqlite_sequence table.
    last_id = db.execute("SELECT seq FROM sqlite_sequence WHERE name = 'orders'").fetchone()[0]
    order_id = f"USR-{last_id + 1}"                          # USR-9995, USR-9996, ...

    cur = db.execute(
        """INSERT INTO orders (order_id, order_date, customer_id, region, category, sub_category,
                               sales, quantity, discount, profit,
                               order_month, discount_band, margin_pct, source)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'user')""",
        (
            order_id, data.order_date.isoformat(), data.customer_id, data.region, data.category,
            data.sub_category, data.sales, data.quantity, data.discount, data.profit,
            data.order_date.strftime("%Y-%m"), discount_band(data.discount), margin,
        ),
    )
    db.commit()
    log.info("Order %s (%s) added for %s, sales %s", order_id, cur.lastrowid, data.customer_id, data.sales)
    return find_order(db, cur.lastrowid)


@api.delete("/api/orders/{row_id}", status_code=204, tags=["orders"], summary="Delete an order added in the app")
def delete_order(row_id: int, db: sqlite3.Connection = Depends(get_db)) -> None:
    order = find_order(db, row_id)
    if order.source != "user":
        # Kaggle rows are history and stay; only orders added in the app can be deleted
        log.warning("Attempt to delete Kaggle order %s", row_id)
        raise HTTPException(status_code=403, detail="Only orders added in the app can be deleted")
    db.execute("DELETE FROM orders WHERE row_id = ?", (row_id,))
    db.commit()
    log.info("Order %s (%s) deleted", order.order_id, row_id)


# ---------- ANALYTICS ----------
@api.get("/api/stats/summary", tags=["analytics"], summary="Headline numbers")
def stats_summary(db: sqlite3.Connection = Depends(get_db)) -> dict:
    row = db.execute("""
        SELECT ROUND(SUM(sales))                                    AS sales,
               ROUND(SUM(profit))                                   AS profit,
               ROUND(SUM(profit) * 100.0 / SUM(sales), 1)           AS margin_pct,
               ROUND(AVG(CASE WHEN profit < 0 THEN 1.0 ELSE 0 END) * 100, 1) AS loss_share_pct,
               COUNT(*)                                             AS order_lines,
               COUNT(DISTINCT customer_id)                          AS customers,
               MIN(order_date)                                      AS first_date,
               MAX(order_date)                                      AS last_date
        FROM orders
        WHERE profit IS NOT NULL
    """).fetchone()
    return dict(row)


@api.get("/api/stats/discounts", tags=["analytics"], summary="1. Do discounts pay off")
def stats_discounts(db: sqlite3.Connection = Depends(get_db)) -> list[dict]:
    rows = db.execute("""
        SELECT discount_band,
               COUNT(*)                                    AS rows_count,
               ROUND(SUM(sales))                           AS sales,
               ROUND(SUM(profit))                          AS profit,
               ROUND(SUM(profit) * 100.0 / SUM(sales), 1)  AS margin_pct
        FROM orders
        GROUP BY discount_band
        ORDER BY margin_pct DESC
    """).fetchall()
    return as_dicts(rows)


@api.get("/api/stats/loss-subcategories", tags=["analytics"], summary="2. Loss-making sub-categories")
def stats_loss_subcategories(db: sqlite3.Connection = Depends(get_db)) -> list[dict]:
    rows = db.execute("""
        SELECT sub_category, ROUND(SUM(sales)) AS sales, ROUND(SUM(profit)) AS profit
        FROM orders
        GROUP BY sub_category
        HAVING SUM(profit) < 0
        ORDER BY profit
    """).fetchall()
    return as_dicts(rows)


@api.get("/api/stats/top-customers", tags=["analytics"], summary="3. Largest customers")
def stats_top_customers(
    n: int = Query(default=10, ge=1, le=50, description="How many customers: 1…50"),
    db: sqlite3.Connection = Depends(get_db),
) -> list[dict]:
    rows = db.execute("""
        SELECT c.customer_name, c.segment,
               ROUND(SUM(o.sales))                                               AS sales,
               ROUND(SUM(o.sales) * 100.0 / (SELECT SUM(sales) FROM orders), 2)  AS share_pct,
               ROUND(SUM(o.profit))                                              AS profit,
               COUNT(DISTINCT o.order_id)                                        AS orders
        FROM orders o
        JOIN customers c ON c.customer_id = o.customer_id
        GROUP BY c.customer_id, c.customer_name, c.segment
        ORDER BY sales DESC
        LIMIT ?
    """, (n,)).fetchall()
    return as_dicts(rows)


@api.get("/api/stats/months", tags=["analytics"], summary="4. Sales by month")
def stats_months(db: sqlite3.Connection = Depends(get_db)) -> list[dict]:
    rows = db.execute("""
        SELECT substr(order_month, 6, 2) AS month, ROUND(SUM(sales)) AS sales
        FROM orders
        GROUP BY month
        ORDER BY month
    """).fetchall()
    return as_dicts(rows)


@api.get("/api/stats/sleeping", tags=["analytics"], summary="5. Customers who stopped buying")
def stats_sleeping(
    days: int = Query(default=365, ge=30, le=2000, description="Days without orders: 30…2000"),
    db: sqlite3.Connection = Depends(get_db),
) -> list[dict]:
    # "today" = the last date in the Kaggle data, so an order added with a future date does not shift it
    rows = db.execute("""
        SELECT c.customer_id, c.customer_name, c.segment,
               MAX(o.order_date) AS last_order,
               CAST(julianday((SELECT MAX(order_date) FROM orders WHERE source = 'kaggle'))
                    - julianday(MAX(o.order_date)) AS INTEGER) AS days_without_orders
        FROM orders o
        JOIN customers c ON c.customer_id = o.customer_id
        GROUP BY c.customer_id, c.customer_name, c.segment
        HAVING days_without_orders > ?
        ORDER BY days_without_orders DESC
    """, (days,)).fetchall()
    return as_dicts(rows)


# ---------- MODEL: will the line make a loss ----------
DISCOUNT_STEPS = [0, 0.1, 0.15, 0.2, 0.3, 0.4, 0.5]      # discounts tried for the advice


@api.post("/api/predict/loss", tags=["model"], summary="Will the order line make a loss")
def predict_loss(data: LossIn) -> LossOut:
    if not MODEL_FILE.exists():
        raise ModelMissing()
    saved = joblib.load(MODEL_FILE)
    model, threshold = saved["model"], saved["threshold"]

    # one table: first row – the user's discount, the rest – the same product at other discounts
    line = data.model_dump()
    rows = pd.DataFrame([line] + [line | {"discount": step} for step in DISCOUNT_STEPS])
    risks = model.predict_proba(rows[FEATURES])[:, 1]

    # walk from the smallest discount up and stop at the first risky one
    safe_discount = None
    for step, step_risk in zip(DISCOUNT_STEPS, risks[1:]):
        if step_risk >= threshold:
            break
        safe_discount = step

    risk = round(float(risks[0]), 2)
    warning = bool(risks[0] >= threshold)
    steps = [RiskStep(discount=d, risk=round(float(r), 3)) for d, r in zip(DISCOUNT_STEPS, risks[1:])]
    log.info("Prediction: %s, discount %s -> risk %s, warning: %s",
             data.sub_category, data.discount, risk, warning)
    return LossOut(risk=risk, warning=warning, threshold=threshold, safe_discount=safe_discount,
                   steps=steps, recall=saved["metrics"]["recall"])
