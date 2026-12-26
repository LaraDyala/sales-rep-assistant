# Rep Assistant – a sales cockpit for field reps

**English** · [Polski](README.pl.md)

Field sales reps give discounts every day, often without knowing whether the order will still make money.
Rep Assistant shows where the business earns and where discounts eat the margin. It lists who to call this week and
**checks a discount before the rep promises it**. A machine-learning model estimates the loss risk of an order line and
suggests the largest safe discount.

The interface is in English, Polish and Ukrainian. It is designed for a tablet, because reps use it on the road.

![Overview](docs/screens/overview_en_light.png)

| New order with a live discount check | Tablet, portrait |
|---|---|
| ![New order](docs/screens/new-order_en_light.png) | ![Tablet](docs/screens/new-order_en_light_tablet-portrait.png) |

## What it does

| Page | For the rep |
|---|---|
| **Overview** | Revenue, profit, margin and the share of loss-making lines. Three charts answer three questions: do discounts pay off, where do we lose money, and when do customers buy. Each chart has a one-line insight and a data table. |
| **Customers** | A call list of customers who stopped ordering (6–24 months), and the top customers with their share of revenue and profit. |
| **Orders** | Order lines with filters, and deleting orders you added yourself. |
| **New order** | The form and the discount check side by side. Every change updates the loss risk, the risk-by-discount curve and the largest safe discount. One tap applies the safe discount. |

## Key findings in the data

| Question | Answer |
|---|---|
| Do discounts pay off? | No. Margin is 29.5% without a discount, 11.9% up to 20%, −15.3% at 21–40% and −77.4% above 40%. |
| Which sub-categories lose money? | 3 of 17: Tables (−$17.7K), Bookcases (−$3.5K) and Supplies (−$1.2K). |
| Who are the largest customers? | The top 10 bring only 6.7% of revenue. The largest one, Sean Miller, loses money. |
| When do customers buy? | November, December and September. February is the weakest month. |
| Who stopped buying? | 99 of 793 customers have not ordered for over a year. |

## The model: will this order line lose money?

Every fifth order line (18.7%) loses money. The rep should know before the deal, while the discount can still change.

- **Predicts:** 1 = the profit will be below zero, 0 = it will not.
- **From:** category, sub-category, amount and discount, the four things the rep types in the form. Profit is not an input, because nobody knows it before the sale.
- **Model:** Random Forest (200 trees, depth ≤ 12) in a scikit-learn `Pipeline` with one-hot encoding. Trained on 80% of the rows; 20% are held out for the test.

| On the held-out 20% | Losses caught (recall) | Warnings that were right (precision) |
|---|---|---|
| Model, threshold 0.5 | 95.7% | 71.3% |
| Rule "discount ≥ 30%" | 72.5% | 96.4% |

The model catches more losses than the simple rule, especially at 15–20% discounts, where the rule says nothing.
The price is more false alarms, but missing a loss costs more than checking a discount twice. ROC AUC is 0.986.

**Safe discount.** The API scores the same product at 0, 10, 15, 20, 30, 40 and 50% and returns the largest discount without a warning.
Example: a $450 chair at 30% has a 97% loss risk; the safe discount is 10%.

**Limits.** The data is one US retailer, 2014–2017. For other markets and new products the estimate is not reliable.
When the pricing policy changes, the model must be retrained. The risk is an estimate, not an exact probability:
rare losses got more weight in training (`class_weight="balanced"`). A person makes the decision.

## How it is built

```
data/*.csv ─> prepare.py ─> db/superstore.db <─ api.py (FastAPI) <─ ui/client.py <─ streamlit_app.py + ui/
 raw data      cleaning       SQLite              REST + model        HTTP or built-in    pages, theme, EN/PL/UA
                                 └─> train_model.py ─> model/loss_model.joblib
```

The interface never reads the database: every number comes from the API. The API can run as a separate server, or
built into the Streamlit process for the online demo (`ui/client.py`). In demo mode the first start creates the
database and trains the model.

| File | What it does |
|---|---|
| `prepare.py` | cleans the CSV and builds the SQLite database |
| `train_model.py` | trains the loss model and compares it with the simple rule |
| `models.py` | data shapes and validation (Pydantic) |
| `api.py` | REST API: orders, customers, analytics, prediction |
| `streamlit_app.py` | entry point: navigation, language, connection |
| `ui/views.py` | the four pages |
| `ui/theme.py` | design tokens, CSS, chart styling, number formats per language |
| `ui/i18n.py` | all interface texts in EN, PL and UA |
| `ui/client.py` | talks to the API: HTTP server or built-in |
| `tests/` | API, model, translations, every page in every language, the main flow |
| `explore.py` | first look at the data and the five SQL questions |
| `docs/take_screens.py` | screenshots for this README (desktop, tablet, three languages, dark mode) |
| `DESIGN.md` | design decisions (in Ukrainian) |

## Run it

Python 3.11 or newer. Download `Sample - Superstore.csv` from the [Kaggle dataset](https://www.kaggle.com/datasets/vivek468/superstore-dataset-final) into the `data/` folder (it is not in the repository). Then, on Windows, from the project folder:

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m streamlit run streamlit_app.py
```

That is all: on the first start the app builds the database and trains the model (about a minute).
It opens at http://localhost:8501. A link can choose the language: `?lang=pl` or `?lang=uk`.

To run the API as a separate server (documentation at http://127.0.0.1:8000/docs):

```powershell
python prepare.py
python train_model.py
python -m fastapi dev api.py
```

Start Streamlit in a second terminal; it finds the server on its own. Settings: `API_MODE` = `auto` (default), `http`
or `embedded`, and `API_URL`.

Tests (need the database and the model):

```powershell
python -m pytest -q
```

## API

| Method and path | What it does | Codes |
|---|---|---|
| `GET /api/orders` | order lines, filters `region`, `category`, `source`, `limit` | 200, 422 |
| `GET /api/orders/{row_id}` | one order line | 200, 404 |
| `POST /api/orders` | add an order | 201, 404, 422 |
| `DELETE /api/orders/{row_id}` | delete an order added in the app | 204, 403, 404 |
| `GET /api/customers` | customer list | 200 |
| `GET /api/stats/...` | `summary`, `discounts`, `loss-subcategories`, `top-customers`, `months`, `sleeping` | 200 |
| `POST /api/predict/loss` | loss risk, safe discount and the risk at each discount step | 200, 422, 503 |
| `GET /api/health` | is the API alive | 200 |

## Data

[Superstore Dataset (Kaggle)](https://www.kaggle.com/datasets/vivek468/superstore-dataset-final): 9,994 order lines of a
US retailer, 2014–2017. Cleaning: column names, types, impossible values, one duplicate removed, postal code kept as text,
new columns `order_month`, `discount_band`, `margin_pct` and `source`.

## Background

This started as my final project in the UNITAR programme *Digital Upskilling for Ukrainian Women*, track
*AI Programming using Python*. The model search (EDA, six algorithms, tuning, error analysis) is in
[homework 9](https://github.com/LaraDyala/unitar-ai-python/tree/main/lesson9). This version adds the redesigned,
tablet-first interface, three languages and the built-in API for an online demo. How AI was used: [AI_USAGE.md](AI_USAGE.md).
