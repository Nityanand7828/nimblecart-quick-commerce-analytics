"""
02_clean_data.py
----------------
Cleans the raw exports in data/raw/ and writes analysis-ready tables to
data/cleaned/. Every fix is counted and written to docs/data_cleaning_log.md
so the work is auditable (an interviewer can ask "how many rows did you drop
and why?" and you have the answer).

Run:  python python/02_clean_data.py
"""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW, OUT = ROOT / "data" / "raw", ROOT / "data" / "cleaned"
OUT.mkdir(parents=True, exist_ok=True)
log = []

def note(table, step, n):
    log.append((table, step, int(n)))

def parse_dates(s, formats):
    """Parse a column that contains several date formats (e.g. ISO and Indian dd/mm/yyyy)."""
    out = pd.Series(pd.NaT, index=s.index)
    for f in formats:
        miss = out.isna()
        out.loc[miss] = pd.to_datetime(s[miss], format=f, errors="coerce")
    return out

# ----------------------------------------------------------------- stores
stores = pd.read_csv(RAW / "dark_stores.csv", parse_dates=["open_date"])
note("dark_stores", "Rows loaded (no issues found)", len(stores))

# --------------------------------------------------------------- products
prod = pd.read_csv(RAW / "products.csv")
note("products", "Rows loaded", len(prod))
n = (prod.product_name != prod.product_name.str.strip()).sum()
prod["product_name"] = prod.product_name.str.strip()
note("products", "Product names with extra spaces trimmed", n)
cat_map = {"fruits & veg": "Fruits & Vegetables", "fruits & vegetables": "Fruits & Vegetables", "f&v": "Fruits & Vegetables",
           "snacks and beverages": "Snacks & Beverages", "snacks & beverages": "Snacks & Beverages",
           "personal care": "Personal Care", "personal-care": "Personal Care"}
before = prod.category.copy()
prod["category"] = prod.category.str.strip().str.lower().map(cat_map).fillna(prod.category.str.strip())
note("products", "Category spellings standardised (e.g. 'F&V' -> 'Fruits & Vegetables')", (before != prod.category).sum())
ratio = (prod.cost_price_inr / prod.mrp_inr).groupby(prod.category).transform("median")
n = prod.cost_price_inr.isna().sum()
prod["cost_price_inr"] = prod.cost_price_inr.fillna((prod.mrp_inr * ratio).round(2))
note("products", "Missing cost price imputed with category median cost-to-MRP ratio", n)

# -------------------------------------------------------------- customers
cust = pd.read_csv(RAW / "customers.csv")
note("customers", "Rows loaded", len(cust))
n = cust.duplicated().sum(); cust = cust.drop_duplicates()
note("customers", "Exact duplicate customer rows removed", n)
city_map = {"bangalore": "Bengaluru", "banglore": "Bengaluru", "bengaluru": "Bengaluru", "delhi": "Delhi NCR",
            "new delhi": "Delhi NCR", "delhi ncr": "Delhi NCR", "bombay": "Mumbai", "mumbai": "Mumbai",
            "hyd": "Hyderabad", "hyderabad": "Hyderabad"}
before = cust.city.copy()
cust["city"] = cust.city.str.strip().str.lower().map(city_map).fillna(cust.city.str.strip())
note("customers", "City names standardised (Bangalore/Banglore -> Bengaluru, Bombay -> Mumbai ...)", (before != cust.city).sum())
gmap = {"m": "Male", "male": "Male", "f": "Female", "female": "Female", "other": "Other"}
before = cust.gender.copy()
cust["gender"] = cust.gender.str.strip().str.lower().map(gmap)
note("customers", "Gender values standardised (M/male/MALE -> Male)", ((before != cust.gender) & before.notna()).sum())
note("customers", "Missing gender set to 'Not specified'", cust.gender.isna().sum())
cust["gender"] = cust.gender.fillna("Not specified")
bad_age = (cust.age < 18) | (cust.age > 80)
note("customers", "Impossible ages (0, 3, 121, 999...) set to missing", bad_age.sum())
cust.loc[bad_age, "age"] = np.nan
note("customers", "Missing ages imputed with city median age", cust.age.isna().sum())
cust["age"] = cust.age.fillna(cust.groupby("city").age.transform("median")).round().astype(int)
note("customers", "Signup dates in dd/mm/yyyy format converted to ISO", cust.signup_date.astype(str).str.contains("/").sum())
cust["signup_date"] = parse_dates(cust.signup_date, ["%Y-%m-%d", "%d/%m/%Y"])
assert cust.signup_date.notna().all() and cust.customer_id.is_unique
cust["age_group"] = pd.cut(cust.age, [17, 24, 34, 44, 54, 80], labels=["18-24", "25-34", "35-44", "45-54", "55+"]).astype(str)

# ----------------------------------------------------------------- orders
orders = pd.read_csv(RAW / "orders.csv")
note("orders", "Rows loaded", len(orders))
n = orders.duplicated().sum(); orders = orders.drop_duplicates()
note("orders", "Exact duplicate order rows removed (double-synced)", n)
assert orders.order_id.is_unique
raw_dt = orders.order_datetime.copy()
orders["order_datetime"] = parse_dates(orders.order_datetime, ["%Y-%m-%d %H:%M:%S", "%d-%m-%Y %H:%M"])
note("orders", "Order timestamps in dd-mm-yyyy format converted", (~raw_dt.str.match(r"^\d{4}-")).sum())
assert orders.order_datetime.notna().all()
before = orders.order_status.copy()
orders["order_status"] = orders.order_status.str.strip().str.lower().map({"delivered": "Delivered", "cancelled": "Cancelled", "canceled": "Cancelled"})
note("orders", "Order status casing/spelling fixed (DELIVERED, Canceled ...)", (before != orders.order_status).sum())
pmap = {"upi": "UPI", "cod": "Cash on Delivery", "cash on delivery": "Cash on Delivery", "card": "Credit/Debit Card",
        "credit/debit card": "Credit/Debit Card", "wallet": "Wallet", "net banking": "Net Banking"}
before = orders.payment_method.copy()
orders["payment_method"] = orders.payment_method.str.strip().str.lower().map(pmap)
note("orders", "Payment method labels standardised (upi/COD/card ...)", ((before != orders.payment_method) & before.notna()).sum())
note("orders", "Missing payment method set to 'Unknown'", orders.payment_method.isna().sum())
orders["payment_method"] = orders.payment_method.fillna("Unknown")
note("orders", "Missing platform set to 'Unknown'", orders.platform.isna().sum())
orders["platform"] = orders.platform.fillna("Unknown")
orders["coupon_code"] = orders.coupon_code.fillna("No Coupon")
orders["cancellation_reason"] = orders.cancellation_reason.fillna("Not cancelled")
n = (~orders.customer_id.isin(cust.customer_id)).sum()
note("orders", "Orders with unknown customer_id (referential check)", n)

# ------------------------------------------------------------ order items
items = pd.read_csv(RAW / "order_items.csv")
note("order_items", "Rows loaded", len(items))
bad = items.quantity <= 0
note("order_items", "Rows with zero/negative quantity removed", bad.sum())
items = items[~bad].copy()
miss = items.unit_price_inr.isna()
items.loc[miss, "unit_price_inr"] = (items.loc[miss, "line_total_inr"] / items.loc[miss, "quantity"]).round(2)
note("order_items", "Missing unit price rebuilt from line_total / quantity", miss.sum())
items["line_total_inr"] = (items.quantity * items.unit_price_inr).round(2)
items = items.merge(prod[["product_id", "cost_price_inr"]], on="product_id", how="left")
items["line_cost_inr"] = (items.quantity * items.cost_price_inr).round(2)
items = items.drop(columns="cost_price_inr")
items = items[items.order_id.isin(orders.order_id)]
items.insert(0, "order_item_id", np.arange(1, len(items) + 1))

# recompute order value from clean items (source of truth)
agg = items.groupby("order_id").agg(gross_item_value_inr=("line_total_inr", "sum"), cogs_inr=("line_cost_inr", "sum"),
                                    items_count=("quantity", "sum")).round(2)
orders = orders.drop(columns="gross_item_value_inr").merge(agg, on="order_id", how="left")

# ------------------------------------------------------------- deliveries
dl = pd.read_csv(RAW / "deliveries.csv")
note("deliveries", "Rows loaded", len(dl))
bad = (dl.actual_delivery_minutes <= 0) | (dl.actual_delivery_minutes > 90)
note("deliveries", "Impossible delivery times (<=0 or >90 min) set to missing, excluded from SLA KPIs", bad.sum())
dl.loc[bad, "actual_delivery_minutes"] = np.nan
dl = dl.merge(orders[["order_id", "store_id"]], on="order_id", how="left")
n = dl.distance_km.isna().sum()
dl["distance_km"] = dl.distance_km.fillna(dl.groupby("store_id").distance_km.transform("median")).round(2)
note("deliveries", "Missing distance imputed with store median distance", n)
bad = ~dl.customer_rating.between(1, 5) & dl.customer_rating.notna()
note("deliveries", "Ratings outside 1-5 (0, 6, 10) set to missing", bad.sum())
dl.loc[bad, "customer_rating"] = np.nan
dl["is_on_time"] = np.where(dl.actual_delivery_minutes.isna(), np.nan, (dl.actual_delivery_minutes <= dl.promised_minutes).astype(float))
dl["delay_minutes"] = (dl.actual_delivery_minutes - dl.promised_minutes).clip(lower=0)
dl = dl.drop(columns="store_id")

# ---------------------------------------------------------------- refunds
ref = pd.read_csv(RAW / "refunds.csv", parse_dates=["refund_date"])
note("refunds", "Rows loaded", len(ref))
ref = ref[ref.order_id.isin(orders.order_id[orders.order_status == "Delivered"])]
ref.insert(0, "refund_id", [f"RF{i:06d}" for i in range(1, len(ref) + 1)])

# --------------------------------------------------------------- marketing
mkt = pd.read_csv(RAW / "marketing_spend.csv")
note("marketing_spend", "Rows loaded (no issues found)", len(mkt))
mkt["campaign_month"] = pd.to_datetime(mkt.campaign_month + "-01")

# ------------------------------------------------ order-level unit economics
PACKAGING, PG_FEE = 6.0, 0.015
orders = orders.merge(dl[["order_id", "rider_payout_inr"]], on="order_id", how="left")
orders = orders.merge(ref.groupby("order_id").refund_amount_inr.sum().rename("refund_amount_inr"), on="order_id", how="left")
deliv = orders.order_status == "Delivered"
orders["refund_amount_inr"] = orders.refund_amount_inr.fillna(0)
orders["net_revenue_inr"] = np.where(deliv, orders.gross_item_value_inr - orders.coupon_discount_inr + orders.delivery_fee_inr, 0).round(2)
orders["cogs_inr"] = np.where(deliv, orders.cogs_inr, 0)
orders["gross_profit_inr"] = np.where(deliv, orders.gross_item_value_inr - orders.coupon_discount_inr - orders.cogs_inr, 0).round(2)
orders["delivery_cost_inr"] = np.where(deliv, orders.rider_payout_inr.fillna(0) + PACKAGING, 0).round(2)
orders["payment_gateway_fee_inr"] = np.where(deliv & (orders.payment_method != "Cash on Delivery"), orders.net_revenue_inr * PG_FEE, 0).round(2)
orders["contribution_margin_inr"] = (orders.net_revenue_inr - orders.cogs_inr - orders.refund_amount_inr
                                     - orders.delivery_cost_inr - orders.payment_gateway_fee_inr).round(2)
orders = orders.drop(columns="rider_payout_inr")
orders["order_date"] = orders.order_datetime.dt.date
orders["order_hour"] = orders.order_datetime.dt.hour
orders = orders.sort_values("order_datetime")

# first-order flag + customer order sequence
orders["customer_order_seq"] = orders.groupby("customer_id").cumcount() + 1
orders["is_first_order"] = (orders.customer_order_seq == 1).map({True: "Yes", False: "No"})

# -------------------------------------------------------------- date table
dates = pd.DataFrame({"date": pd.date_range("2024-01-01", "2025-12-31")})
dates["year"] = dates.date.dt.year
dates["quarter"] = "Q" + dates.date.dt.quarter.astype(str)
dates["month_num"] = dates.date.dt.month
dates["month_name"] = dates.date.dt.strftime("%b")
dates["year_month"] = dates.date.dt.strftime("%Y-%m")
dates["weekday"] = dates.date.dt.strftime("%a")
dates["is_weekend"] = dates.date.dt.weekday.isin([5, 6]).map({True: "Yes", False: "No"})
dates["season"] = dates.month_num.map(lambda m: "Festive (Oct-Nov)" if m in (10, 11) else "Monsoon (Jun-Sep)" if m in (6, 7, 8, 9) else "Regular")

# ----------------------------------------------------------------- write
cust.to_csv(OUT / "dim_customers.csv", index=False, date_format="%Y-%m-%d")
prod.to_csv(OUT / "dim_products.csv", index=False)
stores.to_csv(OUT / "dim_stores.csv", index=False, date_format="%Y-%m-%d")
dates.to_csv(OUT / "dim_date.csv", index=False, date_format="%Y-%m-%d")
orders.to_csv(OUT / "fact_orders.csv", index=False, date_format="%Y-%m-%d %H:%M:%S")
items.to_csv(OUT / "fact_order_items.csv", index=False)
dl.to_csv(OUT / "fact_deliveries.csv", index=False)
ref.to_csv(OUT / "fact_refunds.csv", index=False, date_format="%Y-%m-%d")
mkt.to_csv(OUT / "fact_marketing_spend.csv", index=False, date_format="%Y-%m-%d")

final = {f.stem: sum(1 for _ in open(f)) - 1 for f in sorted(OUT.glob("*.csv"))}
lines = ["# Data cleaning log", "", "Generated by `python/02_clean_data.py`. Every count below is computed, not typed.", "",
         "| Table | Step | Rows affected |", "|---|---|---:|"]
lines += [f"| {t} | {s} | {n:,} |" for t, s, n in log if n or "loaded" in s]
lines += ["", "## Final cleaned tables", "", "| Table | Rows |", "|---|---:|"]
lines += [f"| {k} | {v:,} |" for k, v in final.items()]
(ROOT / "docs").mkdir(exist_ok=True)
(ROOT / "docs" / "data_cleaning_log.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
