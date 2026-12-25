"""
01_generate_data.py
-------------------
Generates a SYNTHETIC (fictional) dataset for "NimbleCart", an invented
quick-commerce company (10-minute grocery delivery) operating dark stores in
12 Indian cities, Jan 2024 - Dec 2025.

No real company's data is used. Business patterns (growth, festive peaks,
delivery delays, refunds, coupon behaviour) are modelled on how the Indian
quick-commerce market typically behaves, so the analysis feels like real work.

The script also injects realistic "dirty data" problems (duplicates, mixed
date formats, inconsistent text, nulls, outliers) into the RAW files, the way
exports from different source systems usually look. Cleaning happens in
02_clean_data.py.

Run:  python python/01_generate_data.py
"""
from pathlib import Path
import numpy as np
import pandas as pd

SEED = 42
rng = np.random.default_rng(SEED)
ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)

START = pd.Timestamp("2024-01-01")
END = pd.Timestamp("2025-12-31 23:59:59")
N_CUSTOMERS = 16000

# ---------------------------------------------------------------- dark stores
city_cfg = [
    # city, state, tier, localities, demand weight, open window
    ("Bengaluru", "Karnataka", "Tier 1", ["Koramangala", "Indiranagar", "HSR Layout", "Whitefield", "Hebbal"], 1.35, "2023"),
    ("Mumbai", "Maharashtra", "Tier 1", ["Andheri West", "Powai", "Bandra", "Thane West"], 1.30, "2023"),
    ("Delhi NCR", "Delhi", "Tier 1", ["Saket", "Dwarka", "Gurugram Sec 49", "Noida Sec 62", "Rohini"], 1.25, "2023"),
    ("Hyderabad", "Telangana", "Tier 1", ["Gachibowli", "Madhapur", "Kukatpally"], 1.10, "2023"),
    ("Pune", "Maharashtra", "Tier 1", ["Baner", "Hinjewadi", "Wakad"], 1.00, "2023"),
    ("Chennai", "Tamil Nadu", "Tier 1", ["Velachery", "Anna Nagar"], 1.00, "2024H1"),
    ("Kolkata", "West Bengal", "Tier 1", ["Salt Lake", "New Town"], 0.95, "2024H1"),
    ("Jaipur", "Rajasthan", "Tier 2", ["Malviya Nagar", "Vaishali Nagar"], 0.75, "2024H2"),
    ("Lucknow", "Uttar Pradesh", "Tier 2", ["Gomti Nagar", "Hazratganj"], 0.70, "2024H2"),
    ("Indore", "Madhya Pradesh", "Tier 2", ["Vijay Nagar"], 0.75, "2024H2"),
    ("Bhopal", "Madhya Pradesh", "Tier 2", ["Arera Colony"], 0.70, "2025H1"),
    ("Chandigarh", "Chandigarh", "Tier 2", ["Sector 17"], 0.65, "2025H1"),
]
code = {"Bengaluru": "BLR", "Mumbai": "MUM", "Delhi NCR": "DEL", "Hyderabad": "HYD", "Pune": "PUN",
        "Chennai": "CHE", "Kolkata": "KOL", "Jaipur": "JAI", "Lucknow": "LKO", "Indore": "IDR",
        "Bhopal": "BPL", "Chandigarh": "CHD"}
open_windows = {"2023": ("2023-03-01", "2023-11-30"), "2024H1": ("2024-02-01", "2024-05-31"),
                "2024H2": ("2024-07-01", "2024-11-30"), "2025H1": ("2025-01-15", "2025-04-30")}

stores = []
for city, state, tier, locs, w, win in city_cfg:
    a, b = pd.Timestamp(open_windows[win][0]), pd.Timestamp(open_windows[win][1])
    for i, loc in enumerate(locs, 1):
        od = a + pd.Timedelta(days=int(rng.integers(0, (b - a).days + 1)))
        avg_dist = rng.uniform(1.3, 2.4)
        congestion = rng.uniform(0, 1.2)
        if loc in ("Hinjewadi", "Wakad"):          # wide catchment, poor roads
            avg_dist, congestion = rng.uniform(3.0, 3.4), 2.6
        if loc in ("Andheri West", "Gurugram Sec 49"):  # heavy traffic
            congestion = 2.2
        area = int(rng.choice([2500, 3000, 3500, 4000]))
        rent_per_sqft = {"Tier 1": rng.uniform(90, 150), "Tier 2": rng.uniform(45, 70)}[tier]
        stores.append(dict(
            store_id=f"DS-{code[city]}-{i:02d}", store_name=f"NimbleCart {loc}", city=city, locality=loc,
            state=state, city_tier=tier, open_date=od.date(), area_sqft=area,
            monthly_rent_inr=int(round(area * rent_per_sqft, -2)),
            _avg_dist=avg_dist, _congestion=congestion, _w=w * rng.uniform(0.85, 1.15),
            _stockout=0.035 if loc in ("Hinjewadi", "Wakad", "Rohini") else 0.012))
stores = pd.DataFrame(stores)

# ------------------------------------------------------------------- products
cat_cfg = {
    # category: (sub-categories, mrp range, gross margin range, n skus, demand weight, refund prob)
    "Fruits & Vegetables": (["Fresh Fruits", "Fresh Vegetables", "Exotics", "Herbs & Leafy"], (20, 160), (0.20, 0.28), 38, 0.20, 0.060),
    "Dairy & Bakery":      (["Milk", "Curd & Paneer", "Bread & Buns", "Butter & Cheese", "Eggs"], (25, 320), (0.10, 0.16), 30, 0.18, 0.030),
    "Snacks & Beverages":  (["Chips & Namkeen", "Biscuits", "Soft Drinks", "Juices", "Chocolates", "Tea & Coffee"], (10, 250), (0.16, 0.24), 48, 0.20, 0.008),
    "Staples":             (["Atta & Flours", "Rice", "Dal & Pulses", "Edible Oil", "Masalas", "Sugar & Salt"], (40, 650), (0.07, 0.12), 40, 0.13, 0.006),
    "Personal Care":       (["Bath & Body", "Hair Care", "Oral Care", "Skin Care", "Shaving"], (40, 450), (0.26, 0.34), 34, 0.09, 0.008),
    "Household":           (["Detergents", "Cleaners", "Dishwash", "Pooja Needs", "Kitchen Tools"], (35, 420), (0.22, 0.30), 28, 0.08, 0.008),
    "Frozen & Instant":    (["Ice Cream", "Frozen Snacks", "Instant Noodles", "Ready to Cook"], (20, 300), (0.18, 0.25), 24, 0.08, 0.020),
    "Baby Care":           (["Diapers", "Baby Food", "Wipes"], (99, 899), (0.15, 0.22), 14, 0.04, 0.006),
}
brands = {
    "Fruits & Vegetables": ["FarmFirst", "GreenRoot", "Nimble Fresh"],
    "Dairy & Bakery": ["DoodhWala", "MorningCrust", "Nimble Daily"],
    "Snacks & Beverages": ["Crunchit", "ChaiGhar", "FizzUp", "Nimble Bites"],
    "Staples": ["AnnPurna Gold", "Desi Kitchen", "Nimble Essentials"],
    "Personal Care": ["Glowveda", "PureLeaf", "Nimble Care"],
    "Household": ["SparkHome", "CleanEdge", "Nimble Home"],
    "Frozen & Instant": ["ChillBox", "2MinuteYum", "Nimble Bites"],
    "Baby Care": ["TinyToes", "LittleLeaf"],
}
products = []
pid = 1001
for cat, (subs, (lo, hi), (mlo, mhi), n, w, rp) in cat_cfg.items():
    for k in range(n):
        sub = subs[k % len(subs)]
        brand = brands[cat][int(rng.integers(0, len(brands[cat])))]
        private = brand.startswith("Nimble")
        mrp = float(np.round(np.exp(rng.uniform(np.log(lo), np.log(hi))) / 5) * 5) or 10.0
        margin = rng.uniform(mlo, mhi) + (0.08 if private else 0)
        products.append(dict(
            product_id=f"P{pid}", product_name=f"{brand} {sub} {['Regular','Premium','Value Pack','Classic','Family Pack','Mini'][k % 6]}",
            category=cat, sub_category=sub, brand=brand, is_private_label="Yes" if private else "No",
            mrp_inr=mrp, cost_price_inr=round(mrp * (1 - margin) * rng.uniform(0.97, 1.0), 2),
            _pop=rng.pareto(1.6) + 0.3, _w=w, _refund=rp))
        pid += 1
products = pd.DataFrame(products)
cat_names = list(cat_cfg)

# ------------------------------------------------------------------ customers
channels = ["Organic", "Referral", "Instagram Ads", "Google Ads", "Influencer", "Offline Flyers"]
ch_p_t1 = [0.30, 0.15, 0.22, 0.20, 0.08, 0.05]
ch_p_t2 = [0.26, 0.17, 0.16, 0.12, 0.07, 0.22]
ch_life = {"Organic": 1.15, "Referral": 1.25, "Instagram Ads": 0.80, "Google Ads": 0.95,
           "Influencer": 0.70, "Offline Flyers": 1.00}

def season_factor(ts):
    m = ts.month
    f = {1: 0.95, 2: 0.92, 3: 1.0, 4: 1.0, 5: 1.02, 6: 1.03, 7: 1.10, 8: 1.08, 9: 1.02, 10: 1.22, 11: 1.25, 12: 1.08}[m]
    return f

# signup dates: demand grows over time (ramp) + festive bump
days = pd.date_range(START, "2025-12-20", freq="D")
dens = np.linspace(1.0, 2.3, len(days)) * np.array([season_factor(d) for d in days])
st_open = pd.to_datetime(stores["open_date"])

cust_rows = []
store_idx = np.arange(len(stores))
for c in range(N_CUSTOMERS):
    d = days[rng.choice(len(days), p=dens / dens.sum())]
    live = np.where(st_open <= d)[0]
    wts = stores.loc[live, "_w"].values
    s = stores.loc[rng.choice(live, p=wts / wts.sum())]
    tier = s["city_tier"]
    ch = rng.choice(channels, p=ch_p_t1 if tier == "Tier 1" else ch_p_t2)
    member_p = {"Organic": 0.22, "Referral": 0.24}.get(ch, 0.13)
    age = int(np.clip(rng.gamma(9, 3.4), 18, 64))
    cust_rows.append(dict(customer_id=f"C{100001 + c}", signup_date=d.date(), home_store_id=s["store_id"],
                          city=s["city"], age=age,
                          gender=rng.choice(["Male", "Female", "Other"], p=[0.55, 0.43, 0.02]),
                          acquisition_channel=ch,
                          is_nimblepass_member="Yes" if rng.random() < member_p else "No"))
customers = pd.DataFrame(cust_rows)

# --------------------------------------------------------- orders simulation
hour_w = np.array([1, 0.5, 0.3, 0.2, 0.2, 0.4, 1.5, 3.5, 5.0, 4.6, 3.6, 3.2, 3.4, 3.2, 2.8, 2.8,
                   3.2, 4.2, 5.4, 6.8, 7.4, 6.6, 4.4, 2.2], dtype=float)
hour_p = hour_w / hour_w.sum()
pay_t1 = (["UPI", "Credit/Debit Card", "Cash on Delivery", "Wallet", "Net Banking"], [0.63, 0.16, 0.09, 0.08, 0.04])
pay_t2 = (["UPI", "Credit/Debit Card", "Cash on Delivery", "Wallet", "Net Banking"], [0.60, 0.09, 0.22, 0.06, 0.03])
store_by_id = stores.set_index("store_id")

def delivery_minutes(store, dist, ts):
    h = ts.hour
    peak = 2.8 if 18 <= h <= 21 else (1.2 if 8 <= h <= 10 else 0)
    rain = (rng.random() < 0.35) * rng.uniform(1.5, 5.0) if ts.month in (7, 8, 9) else 0
    festive = 1.5 if ts.month in (10, 11) else 0
    m = 3.2 + 2.25 * dist + peak + rain + festive + store["_congestion"] + rng.normal(0, 1.7)
    return max(4.0, round(m, 1))

order_rows = []
oid = 5000001
for c in customers.itertuples(index=False):
    s = store_by_id.loc[c.home_store_id]
    member = c.is_nimblepass_member == "Yes"
    first = pd.Timestamp(c.signup_date) + pd.Timedelta(days=int(rng.integers(0, 3)))
    if first > END:
        continue
    # first order delivery experience drives retention
    first_ts = first + pd.Timedelta(hours=int(rng.choice(24, p=hour_p)), minutes=int(rng.integers(0, 60)))
    first_dist = round(float(np.clip(rng.lognormal(np.log(s["_avg_dist"]), 0.35), 0.3, 7.5)), 2)
    first_mins = delivery_minutes(s, first_dist, first_ts)
    first_prom = 10 if first_dist <= 2.0 else 15
    first_late = first_mins > first_prom
    paid_first_coupon = c.acquisition_channel in ("Instagram Ads", "Google Ads", "Influencer") and rng.random() < 0.55
    life_mean = 260 * ch_life[c.acquisition_channel] * (1.9 if member else 1.0) * (0.50 if first_late else 1.0) * (0.70 if paid_first_coupon else 1.0)
    life = rng.exponential(life_mean)
    last = min(first + pd.Timedelta(days=life), END)
    rate = (2.9 if member else 1.05) * rng.lognormal(0, 0.45)   # orders per 30 days while active
    n_more = rng.poisson(rate * max((last - first).days, 0) / 30)
    more_days = np.sort(rng.uniform(0, max((last - first).total_seconds(), 1), n_more))
    ts_list = [first_ts] + [first.normalize() + pd.Timedelta(seconds=float(x)) for x in more_days]
    for j, ts in enumerate(ts_list):
        if j > 0:
            # keep realistic hour profile; weekend evenings get more orders
            ts = ts.normalize() + pd.Timedelta(hours=int(rng.choice(24, p=hour_p)), minutes=int(rng.integers(0, 60)))
            if ts > END:
                continue
            # seasonal thinning (festive months keep more orders)
            if rng.random() > season_factor(ts) / 1.25:
                continue
        dist = first_dist if j == 0 else round(float(np.clip(rng.lognormal(np.log(s["_avg_dist"]), 0.35), 0.3, 7.5)), 2)
        mins = first_mins if j == 0 else delivery_minutes(s, dist, ts)
        prom = 10 if dist <= 2.0 else 15
        coupon = None
        if j == 0:
            coupon = "FLAT150" if paid_first_coupon else ("NEW50" if rng.random() < 0.6 else None)
        elif ts.month in (10, 11) and rng.random() < 0.25:
            coupon = "FEST20"
        elif member and rng.random() < 0.30:
            coupon = "NIMBLE10"
        elif rng.random() < 0.05:
            coupon = "FLAT150"
        pay_opts, pay_p = pay_t1 if s["city_tier"] == "Tier 1" else pay_t2
        pay = rng.choice(pay_opts, p=pay_p)
        platform = rng.choice(["Android", "iOS", "Web"], p=[0.68, 0.23, 0.09])
        late_pred = mins > prom + 4
        p_cancel = 0.018 + (0.09 if late_pred else 0) + s["_stockout"] + (0.03 if pay == "Cash on Delivery" else 0)
        cancelled = rng.random() < p_cancel
        order_rows.append(dict(order_id=f"ORD{oid}", customer_id=c.customer_id, store_id=s.name,
                               order_datetime=ts, platform=platform, payment_method=pay, coupon_code=coupon,
                               x_dist=dist, x_mins=mins, x_prom=prom, x_member=member, x_cancel=cancelled))
        oid += 1
orders = pd.DataFrame(order_rows).sort_values("order_datetime").reset_index(drop=True)
print("orders simulated:", len(orders))

# ------------------------------------------------------------- order items
hour_cat_boost = {  # morning = dairy/bakery, night = snacks/frozen
    "morning": {"Dairy & Bakery": 2.2, "Fruits & Vegetables": 1.3},
    "night": {"Snacks & Beverages": 1.8, "Frozen & Instant": 1.9},
}
prod_arr = {}
for cname in cat_names:
    pool = products[products.category == cname]
    prod_arr[cname] = dict(idx=pool.index.values, p=(pool._pop / pool._pop.sum()).values)
P = products.reset_index(drop=True)
base_cat_w = np.array([cat_cfg[c][4] for c in cat_names])
item_rows, refund_rows = [], []
order_extra = []
for o in orders.itertuples(index=False):
    h = o.order_datetime.hour
    w = base_cat_w.copy()
    period = "morning" if 6 <= h <= 10 else ("night" if h >= 21 or h <= 2 else None)
    if period:
        for cname, b in hour_cat_boost[period].items():
            w[cat_names.index(cname)] *= b
    if o.order_datetime.month in (10, 11):
        w[cat_names.index("Snacks & Beverages")] *= 1.4; w[cat_names.index("Household")] *= 1.5
    n_items = 1 + rng.poisson(1.9 + (0.7 if o.x_member else 0))
    infl = 1.045 if o.order_datetime.year == 2025 else 1.0
    cart = 0.0; cost = 0.0
    lines = []
    cats = rng.choice(len(cat_names), size=n_items, p=w / w.sum())
    qtys = rng.choice([1, 2, 3, 4], size=n_items, p=[0.68, 0.23, 0.07, 0.02])
    discs = rng.choice([0, 0.05, 0.10, 0.15], size=n_items, p=[0.45, 0.25, 0.2, 0.1])
    for ci, qty, disc in zip(cats, qtys, discs):
        a = prod_arr[cat_names[ci]]
        p = P.loc[a["idx"][rng.choice(len(a["idx"]), p=a["p"])]]
        price = round(p.mrp_inr * infl * (1 - disc), 2)
        lines.append((p, int(qty), price))
    # merge duplicate SKUs in same order
    merged = {}
    for p, qty, price in lines:
        if p.product_id in merged:
            merged[p.product_id][1] += qty
        else:
            merged[p.product_id] = [p, qty, price]
    for p, qty, price in merged.values():
        line = round(qty * price, 2)
        cart += line; cost += qty * p.cost_price_inr
        item_rows.append(dict(order_id=o.order_id, product_id=p.product_id, quantity=qty,
                              unit_price_inr=price, line_total_inr=line))
        if not o.x_cancel:
            rp = p._refund * (1.6 if (p.category == "Fruits & Vegetables" and o.order_datetime.month in (6, 7, 8, 9)) else 1.0)
            rp *= 1.5 if o.x_mins > o.x_prom + 5 else 1.0
            if rng.random() < rp:
                reason = rng.choice(["Damaged item", "Quality issue", "Near expiry / expired", "Wrong item", "Missing item"],
                                    p=[0.22, 0.38, 0.14, 0.12, 0.14] if p.category in ("Fruits & Vegetables", "Dairy & Bakery") else [0.35, 0.10, 0.10, 0.25, 0.20])
                amt = line if reason in ("Damaged item", "Wrong item", "Missing item", "Near expiry / expired") else round(line * rng.uniform(0.4, 1.0), 2)
                refund_rows.append(dict(order_id=o.order_id, product_id=p.product_id, refund_reason=reason,
                                        refund_amount_inr=round(amt, 2),
                                        refund_date=(o.order_datetime + pd.Timedelta(hours=float(rng.uniform(1, 30)))).date()))
    # coupon value
    disc_amt = 0.0
    if o.coupon_code == "NEW50" and cart >= 199: disc_amt = 50
    elif o.coupon_code == "FLAT150" and cart >= 499: disc_amt = 150
    elif o.coupon_code == "FEST20": disc_amt = min(0.20 * cart, 100)
    elif o.coupon_code == "NIMBLE10": disc_amt = min(0.10 * cart, 75)
    coupon = o.coupon_code if disc_amt > 0 else None
    fee = 0 if (o.x_member or cart >= 199) else (25 if o.order_datetime.year == 2024 else 30)
    order_extra.append(dict(order_id=o.order_id, gross_item_value_inr=round(cart, 2), coupon_code=coupon,
                            coupon_discount_inr=round(disc_amt, 2), delivery_fee_inr=fee,
                            x_cogs=round(cost, 2)))
items = pd.DataFrame(item_rows)
refunds = pd.DataFrame(refund_rows)
ox = pd.DataFrame(order_extra)
orders = orders.drop(columns="coupon_code").merge(ox, on="order_id")
orders["order_status"] = np.where(orders.x_cancel, "Cancelled", "Delivered")
cancel_reasons = ["Delivery taking too long", "Item out of stock", "Payment failed", "Ordered by mistake", "Address issue"]
orders["cancellation_reason"] = None
cmask = orders.x_cancel
late_c = cmask & (orders.x_mins > orders.x_prom + 4)
orders.loc[late_c, "cancellation_reason"] = "Delivery taking too long"
other_c = cmask & ~late_c
orders.loc[other_c, "cancellation_reason"] = rng.choice(cancel_reasons[1:], size=other_c.sum(), p=[0.40, 0.22, 0.25, 0.13])

# -------------------------------------------------------------- deliveries
dl = orders.loc[~orders.x_cancel, ["order_id", "store_id", "order_datetime", "x_dist", "x_mins", "x_prom"]].copy()
dl["rider_id"] = [f"R{rng.integers(1, 61):02d}-{sid.split('-')[1]}{sid.split('-')[2]}" for sid in dl.store_id]
dl["distance_km"] = dl.x_dist
dl["promised_minutes"] = dl.x_prom
dl["actual_delivery_minutes"] = dl.x_mins
rated = rng.random(len(dl)) < 0.48
late = dl.x_mins > dl.x_prom
mu = 4.55 - 0.95 * late - 0.06 * np.clip(dl.x_mins - dl.x_prom, 0, 15)
r = np.clip(np.round(rng.normal(mu, 0.75)), 1, 5)
dl["customer_rating"] = np.where(rated, r, np.nan)
dl["rider_payout_inr"] = np.round(28 + 6.5 * dl.x_dist + np.where(dl.order_datetime.dt.hour.isin([23, 0, 1, 2, 3, 4, 5]), 12, 0), 2)
deliveries = dl[["order_id", "rider_id", "distance_km", "promised_minutes", "actual_delivery_minutes", "customer_rating", "rider_payout_inr"]]

# --------------------------------------------------------- marketing spend
cust_month = customers.assign(month=pd.to_datetime(customers.signup_date).dt.to_period("M"))
cac = {"Instagram Ads": 285, "Google Ads": 220, "Influencer": 465, "Offline Flyers": 140, "Referral": 100}
camp = []
cid = 1
for (m, city, ch), g in cust_month[cust_month.acquisition_channel.isin(cac)].groupby(["month", "city", "acquisition_channel"]):
    n = len(g)
    spend = round(n * cac[ch] * rng.uniform(0.8, 1.25), -1)
    impressions = int(spend * {"Instagram Ads": 95, "Google Ads": 60, "Influencer": 140, "Offline Flyers": 12, "Referral": 0}[ch] * rng.uniform(0.8, 1.2))
    clicks = int(impressions * {"Instagram Ads": 0.018, "Google Ads": 0.035, "Influencer": 0.012, "Offline Flyers": 0.0, "Referral": 0}[ch]) if impressions else 0
    camp.append(dict(campaign_id=f"CMP{cid:04d}", campaign_month=str(m), city=city, channel=ch,
                     campaign_name=f"{ch.split()[0]}_{code[city]}_{m.strftime('%b%y')}",
                     spend_inr=spend, impressions=impressions, clicks=clicks))
    cid += 1
campaigns = pd.DataFrame(camp)

# ----------------------------------------------- inject realistic dirty data
def dirty_text(series, variants, frac):
    s = series.astype(object).copy()
    idx = s.sample(frac=frac, random_state=SEED).index
    s.loc[idx] = [rng.choice(variants.get(v, [v])) for v in s.loc[idx]]
    return s

raw_orders = orders[["order_id", "customer_id", "store_id", "order_datetime", "platform", "payment_method",
                     "coupon_code", "gross_item_value_inr", "coupon_discount_inr", "delivery_fee_inr",
                     "order_status", "cancellation_reason"]].copy()
dt = raw_orders.order_datetime.dt.strftime("%Y-%m-%d %H:%M:%S")
alt = raw_orders.sample(frac=0.04, random_state=1).index          # mixed date format from old POS export
dt.loc[alt] = raw_orders.loc[alt, "order_datetime"].dt.strftime("%d-%m-%Y %H:%M")
raw_orders["order_datetime"] = dt
raw_orders["order_status"] = dirty_text(raw_orders.order_status, {"Delivered": ["delivered", "DELIVERED", "Delivered "], "Cancelled": ["cancelled", "Canceled", "CANCELLED"]}, 0.06)
raw_orders["payment_method"] = dirty_text(raw_orders.payment_method, {"UPI": ["upi", "Upi ", "UPI "], "Cash on Delivery": ["COD", "cod"], "Credit/Debit Card": ["Card", "card"]}, 0.07)
raw_orders.loc[raw_orders.sample(frac=0.015, random_state=2).index, "payment_method"] = np.nan
raw_orders.loc[raw_orders.sample(frac=0.01, random_state=3).index, "platform"] = np.nan
dups = raw_orders.sample(frac=0.012, random_state=4)              # double-synced rows
raw_orders = pd.concat([raw_orders, dups]).sample(frac=1, random_state=5).reset_index(drop=True)

raw_cust = customers.copy()
raw_cust["city"] = dirty_text(raw_cust.city, {"Bengaluru": ["Bangalore", "bengaluru", "BENGALURU ", "Banglore"], "Delhi NCR": ["Delhi", "New Delhi", "delhi ncr"], "Mumbai": ["Bombay", "mumbai "], "Hyderabad": ["Hyd", "hyderabad"]}, 0.08)
raw_cust["gender"] = dirty_text(raw_cust.gender, {"Male": ["M", "male", "MALE"], "Female": ["F", "female", "FEMALE"]}, 0.10)
raw_cust.loc[raw_cust.sample(frac=0.02, random_state=6).index, "gender"] = np.nan
ages = raw_cust.sample(frac=0.006, random_state=7).index
raw_cust.loc[ages, "age"] = rng.choice([0, 3, 121, 150, 999], size=len(ages))
raw_cust.loc[raw_cust.sample(frac=0.01, random_state=8).index, "age"] = np.nan
sd = pd.to_datetime(raw_cust.signup_date).dt.strftime("%Y-%m-%d")
alt = raw_cust.sample(frac=0.05, random_state=9).index
sd.loc[alt] = pd.to_datetime(raw_cust.loc[alt, "signup_date"]).dt.strftime("%d/%m/%Y")
raw_cust["signup_date"] = sd
raw_cust = pd.concat([raw_cust, raw_cust.sample(n=180, random_state=10)]).reset_index(drop=True)

raw_prod = products[[c for c in products.columns if not c.startswith("_")]].copy()
raw_prod["category"] = dirty_text(raw_prod.category, {"Fruits & Vegetables": ["Fruits & Veg", "fruits & vegetables", "F&V"], "Snacks & Beverages": ["Snacks and Beverages", "snacks & beverages"], "Personal Care": ["personal care", "Personal-Care"]}, 0.12)
raw_prod.loc[raw_prod.sample(n=7, random_state=11).index, "cost_price_inr"] = np.nan
raw_prod["product_name"] = raw_prod.product_name.where(rng.random(len(raw_prod)) > 0.08, "  " + raw_prod.product_name + " ")

raw_items = items.copy()
bad = raw_items.sample(n=60, random_state=12).index
raw_items.loc[bad, "quantity"] = rng.choice([0, -1, -2], size=len(bad))
raw_items.loc[raw_items.sample(n=90, random_state=13).index, "unit_price_inr"] = np.nan

raw_del = deliveries.copy()
o_idx = raw_del.sample(n=140, random_state=14).index
raw_del.loc[o_idx, "actual_delivery_minutes"] = rng.choice([0, -5, 240, 480, 999], size=len(o_idx))
raw_del.loc[raw_del.sample(n=220, random_state=15).index, "distance_km"] = np.nan
r_idx = raw_del.sample(n=75, random_state=16).index
raw_del.loc[r_idx, "customer_rating"] = rng.choice([0, 6, 10], size=len(r_idx))

raw_stores = stores[[c for c in stores.columns if not c.startswith("_") and c != "monthly_rent_inr"]]

raw_stores.to_csv(RAW / "dark_stores.csv", index=False)
raw_prod.to_csv(RAW / "products.csv", index=False)
raw_cust.to_csv(RAW / "customers.csv", index=False)
raw_orders.to_csv(RAW / "orders.csv", index=False)
raw_items.to_csv(RAW / "order_items.csv", index=False)
raw_del.to_csv(RAW / "deliveries.csv", index=False)
refunds.to_csv(RAW / "refunds.csv", index=False)
campaigns.to_csv(RAW / "marketing_spend.csv", index=False)
for f in sorted(RAW.glob("*.csv")):
    print(f"{f.name:22s} {sum(1 for _ in open(f)) - 1:>8,} rows")
