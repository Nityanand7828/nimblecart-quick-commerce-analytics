# Data dictionary

All money is in Indian rupees (₹, suffix `_inr`). Revenue KPIs count **delivered** orders only. Data is synthetic.

## dim_stores (31 rows): one row per dark store
| Column | Meaning |
|---|---|
| store_id | Store key, e.g. DS-BLR-01 |
| store_name, locality, city, state | Location |
| city_tier | Tier 1 (metros) or Tier 2 |
| open_date | Launch date (Tier-2 stores opened Jul 2024 to Apr 2025) |
| area_sqft | Store size |

## dim_products (256 rows): one row per SKU
| Column | Meaning |
|---|---|
| product_id, product_name | SKU key and name (invented brands) |
| category, sub_category | 8 categories, 38 sub-categories |
| brand, is_private_label | "Nimble ..." brands are NimbleCart's own label |
| mrp_inr, cost_price_inr | Printed price and purchase cost |

## dim_customers (16,000 rows): one row per customer
| Column | Meaning |
|---|---|
| customer_id | Customer key |
| signup_date, home_store_id, city | When and where they joined |
| age, age_group, gender | Demographics (cleaned) |
| acquisition_channel | Organic, Referral, Instagram Ads, Google Ads, Influencer, Offline Flyers |
| is_nimblepass_member | Paid membership (free delivery, member coupon) |

## dim_date (731 rows): calendar for 2024-2025
`date, year, quarter, month_num, month_name, year_month, weekday, is_weekend, season` (Festive = Oct-Nov, Monsoon = Jun-Sep).

## fact_orders (125,388 rows): one row per order
| Column | Meaning |
|---|---|
| order_id, customer_id, store_id | Keys |
| order_datetime, order_date, order_hour | When it was placed |
| platform, payment_method | Android/iOS/Web; UPI, Card, COD, Wallet, Net Banking |
| coupon_code, coupon_discount_inr | Coupon used and its value |
| delivery_fee_inr | Fee charged (₹0 for members or carts ≥ ₹199) |
| order_status, cancellation_reason | Delivered or Cancelled, and why |
| gross_item_value_inr (GMV) | Sum of item selling prices |
| cogs_inr | Product cost of the items |
| net_revenue_inr | GMV − coupon + delivery fee (0 if cancelled) |
| gross_profit_inr | GMV − coupon − product cost |
| refund_amount_inr | Refunds issued on the order |
| delivery_cost_inr | Rider payout + ₹6 packaging |
| payment_gateway_fee_inr | 1.5% of revenue for online payments |
| contribution_margin_inr | Net revenue − product cost − refunds − delivery cost − gateway fee |
| customer_order_seq, is_first_order | 1 for the customer's first order, 2 for the second, ... |

## fact_order_items (392,211 rows): one row per product in an order
`order_item_id, order_id, product_id, quantity, unit_price_inr, line_total_inr, line_cost_inr`

## fact_deliveries (120,723 rows): one row per delivered order
| Column | Meaning |
|---|---|
| rider_id, distance_km | Who delivered and how far |
| promised_minutes | 10 min if ≤ 2 km, else 15 min |
| actual_delivery_minutes | Time taken (blank if the raw value was impossible) |
| is_on_time, delay_minutes | 1 if actual ≤ promised; minutes late |
| customer_rating | 1-5 stars, blank if not rated (about half rate) |
| rider_payout_inr | Paid to the rider |

## fact_refunds (9,453 rows)
`refund_id, order_id, product_id, refund_reason, refund_amount_inr, refund_date`

## fact_marketing_spend (1,129 rows): one row per city × channel × month
`campaign_id, campaign_month, city, channel, campaign_name, spend_inr, impressions, clicks`
