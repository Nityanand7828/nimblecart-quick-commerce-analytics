"""
07_impact_estimates.py
----------------------
Rough, clearly-labelled "what if" estimates behind each recommendation in
docs/insights_and_recommendations.md. Simple assumptions, shown in the output.
Run:  python python/07_impact_estimates.py
"""
from pathlib import Path
import json
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
C, OUT = ROOT / "data" / "cleaned", ROOT / "outputs"
o = pd.read_csv(C / "fact_orders.csv", parse_dates=["order_datetime"])
dl = pd.read_csv(C / "fact_deliveries.csv"); st = pd.read_csv(C / "dim_stores.csv")
K = json.loads((OUT / "kpi_summary.json").read_text())
o25 = o[o.order_datetime.dt.year == 2025].merge(st[["store_id", "store_name"]], on="store_id")
D25 = o25[o25.order_status == "Delivered"]
E = {}

# 1. Pune stores: bring cancellation down to network average
pune = o25[o25.store_name.isin(["NimbleCart Wakad", "NimbleCart Hinjewadi"])]
gap = (pune.order_status == "Cancelled").mean() - K["network_cancel_2025"] / 100
aov25 = D25.net_revenue_inr.mean(); cm25 = D25.contribution_margin_inr.mean()
E["pune_orders_2025"] = int(len(pune))
E["pune_orders_recovered"] = round(len(pune) * gap)
E["pune_revenue_recovered"] = round(len(pune) * gap * aov25)

# 2. Stock-outs: halve stock-out cancellations
so = o25[(o25.order_status == "Cancelled") & (o25.cancellation_reason == "Item out of stock")]
E["stockout_cancels_2025"] = int(len(so)); E["stockout_gmv_2025"] = round(so.gross_item_value_inr.sum())
E["stockout_half_revenue"] = round(len(so) * 0.5 * aov25)

# 3. Coupons: re-price FLAT150 to "₹75 off above ₹599" and cap FEST20 at ₹60
f150 = D25[D25.coupon_code == "FLAT150"]; f20 = D25[D25.coupon_code == "FEST20"]
E["flat150_orders_2025"] = int(len(f150)); E["flat150_cm_2025"] = round(f150.contribution_margin_inr.sum())
E["flat150_saving"] = round(len(f150) * 75)
E["fest20_orders_2025"] = int(len(f20)); E["fest20_cm_2025"] = round(f20.contribution_margin_inr.sum())
E["fest20_saving"] = round((f20.coupon_discount_inr - f20.coupon_discount_inr.clip(upper=60)).sum())

# 4. Marketing: move half of Influencer + Instagram spend to Referral
ch = pd.read_csv(OUT / "channel_cac_vs_value.csv", index_col=0)
moved = 0.5 * (ch.loc["Influencer", "spend"] + ch.loc["Instagram Ads", "spend"])
lost_cust = 0.5 * (ch.loc["Influencer", "new_customers"] + ch.loc["Instagram Ads", "new_customers"])
gained = moved / (ch.loc["Referral", "cac"] * 2.0)          # assume referral CAC doubles at higher volume (conservative)
E["spend_moved"] = round(moved); E["customers_lost"] = round(lost_cust); E["customers_gained"] = round(gained)
E["value_change"] = round(gained * ch.loc["Referral", "avg_contribution_per_customer"]
                          - 0.5 * ch.loc["Influencer", "new_customers"] * ch.loc["Influencer", "avg_contribution_per_customer"]
                          - 0.5 * ch.loc["Instagram Ads", "new_customers"] * ch.loc["Instagram Ads", "avg_contribution_per_customer"])

# 5. Membership: convert 5% of active non-members (2025)
mem = pd.read_csv(OUT / "membership_summary.csv", index_col=0)
cust = pd.read_csv(C / "dim_customers.csv")
act_nm = D25.merge(cust, on="customer_id").query("is_nimblepass_member == 'No'").customer_id.nunique()
conv = round(act_nm * 0.05)
E["active_nonmembers_2025"] = int(act_nm); E["members_converted"] = int(conv)
E["extra_orders_per_year"] = round(conv * (mem.loc["Yes", "avg_orders"] - mem.loc["No", "avg_orders"]) / 2)  # 2-year averages -> per year
E["extra_revenue_per_year"] = round(E["extra_orders_per_year"] * aov25)

# 6. Private label: +5 pts share of item revenue
it = pd.read_csv(C / "fact_order_items.csv").merge(D25[["order_id"]], on="order_id")
rev25 = it.line_total_inr.sum()
E["private_label_extra_gross_profit"] = round(rev25 * 0.05 * (K["private_label_gm_pct"] - K["branded_gm_pct"]) / 100)

# 7. First-order priority: late first orders
first = o[o.customer_order_seq == 1].merge(dl[["order_id", "is_on_time"]], on="order_id")
late_first = int((first.is_on_time == 0).sum())
E["late_first_orders"] = late_first
E["orders_gap_per_customer"] = round(K["orders_if_first_on_time"] - K["orders_if_first_late"], 1)
E["late_first_lost_orders_if_half_fixed"] = round(late_first * 0.5 * E["orders_gap_per_customer"])
E["aov_2025"] = round(aov25, 1); E["cm_per_order_2025"] = round(cm25, 1)
E = {k: v for k, v in E.items() if v is not None}
(OUT / "impact_estimates.json").write_text(json.dumps(E, indent=2))
print(json.dumps(E, indent=1))
