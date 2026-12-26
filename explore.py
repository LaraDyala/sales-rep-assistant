# explore.py – FIRST LOOK at the data.
# Run it cell by cell: a "Run Cell" link appears above every # %% line (VS Code).
# What you see here became the plan for prepare.py.

# %%
import pandas as pd

df = pd.read_csv("data/Sample - Superstore.csv", encoding="latin-1")
df.head()

# %%
df.shape                  # rows and columns

# %%
df.info()                 # column types: were dates read as text (str)?

# %%
df.isna().sum()           # missing values per column

# %%
df.duplicated().sum()     # full duplicates (row_id is always different!)

# %%
df.drop(columns="Row ID").duplicated().sum()   # duplicates ignoring Row ID

# %%
df.describe()             # min and max: negative sales? discount above 1?

# %%
df["Country"].value_counts()    # how many countries?

# %%
df["Postal Code"].head()        # the postal code became a number: 01040 -> 1040

# %%
df.groupby("Discount")["Profit"].sum()   # first hint for the questions: discount vs profit


# =====================================================================
# QUESTIONS TO THE DATA. Run python prepare.py first.
# Every question has one query and a one-sentence answer.
# =====================================================================

# %%
import sqlite3

import pandas as pd

db = sqlite3.connect("db/superstore.db")
pd.read_sql("SELECT COUNT(*) AS orders_rows FROM orders", db)   # should be 9993

# %%
# QUESTION 1 (group comparison). Do discounts pay off?
pd.read_sql("""
    SELECT discount_band,
           COUNT(*)                                AS rows_count,
           ROUND(SUM(sales))                       AS sales,
           ROUND(SUM(profit))                      AS profit,
           ROUND(SUM(profit) * 100.0 / SUM(sales), 1) AS margin_pct
    FROM orders
    GROUP BY discount_band
    ORDER BY margin_pct DESC
""", db)
# Answer: no. Without a discount the margin is 29.5%, up to 20% it is 11.9%, and from 21% sales lose money
# (21–40%: −15.3%, over 40%: −77.4%).

# %%
# QUESTION 2 (distribution). Which sub-categories lose money?
pd.read_sql("""
    SELECT sub_category,
           ROUND(SUM(sales))  AS sales,
           ROUND(SUM(profit)) AS profit
    FROM orders
    GROUP BY sub_category
    HAVING SUM(profit) < 0
    ORDER BY profit
""", db)
# Answer: only 3 of 17 – Tables (−17.7K), Bookcases (−3.5K) and Supplies (−1.2K); tables cost the most.

# %%
# QUESTION 3 (top N + JOIN of two tables). Who are the 10 largest customers?
pd.read_sql("""
    SELECT c.customer_name,
           c.segment,
           ROUND(SUM(o.sales))        AS sales,
           ROUND(SUM(o.sales) * 100.0 / (SELECT SUM(sales) FROM orders), 2) AS share_pct,
           ROUND(SUM(o.profit))       AS profit,
           COUNT(DISTINCT o.order_id) AS orders
    FROM orders o
    JOIN customers c ON c.customer_id = o.customer_id
    GROUP BY c.customer_id, c.customer_name, c.segment
    ORDER BY sales DESC
    LIMIT 10
""", db)
# Answer: the top 10 bring only 6.7% of revenue, the largest about 1% – the business does not depend on a few buyers.
# The biggest customer, Sean Miller, loses money (−1,981): 94% of his purchases had a discount over 40% (see question 1).
# Tamara Chand, with less revenue, brings the highest profit of all 793 customers (8,981). Seven of the top 10 are Consumers.

# %%
# QUESTION 4 (change over time). In which months do we sell most?
# substr(order_month, 6, 2) takes only the month '11' from '2016-11', so all four Novembers add up
pd.read_sql("""
    SELECT substr(order_month, 6, 2) AS month,
           ROUND(SUM(sales))         AS sales
    FROM orders
    GROUP BY substr(order_month, 6, 2)
    ORDER BY month
""", db)
# Answer: sales are seasonal – highest in November, December and September, lowest in January and February
# (February is almost six times smaller than November).

# %%
# QUESTION 5 (sales rep brief). Which customers went quiet – no orders for over a year?
# julianday turns a date into a number of days; the difference of two julianday values = days between the dates.
# "Today" = the last date in the data (subquery).
pd.read_sql("""
    SELECT c.customer_name,
           MAX(o.order_date) AS last_order,
           CAST(julianday((SELECT MAX(order_date) FROM orders))
                - julianday(MAX(o.order_date)) AS INTEGER) AS days_without_orders
    FROM orders o
    JOIN customers c ON c.customer_id = o.customer_id
    GROUP BY c.customer_id, c.customer_name
    HAVING days_without_orders > 365
    ORDER BY days_without_orders DESC
""", db)
# Answer: 99 customers (12% of 793) have not ordered for over a year, some for over 1,000 days.
# That is the rep's call list: who to phone and ask why.
