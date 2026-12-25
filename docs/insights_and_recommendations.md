# Business insights and recommendations

**Company:** NimbleCart (fictional), 10-minute grocery delivery, 31 dark stores in 12 Indian cities
**Period:** January 2024 to December 2025 | **Data:** synthetic, 1.25 lakh orders, 3.9 lakh order lines
**Audience:** CEO, COO, Head of Growth

> All figures come from `outputs/kpi_summary.json`, `outputs/impact_estimates.json` and `sql/query_results.md`. Impact estimates are simple "what if" sizing with the assumption written next to each one, not forecasts.

---

## Executive summary

NimbleCart grew net revenue **152% year on year** (₹2.03 Cr in 2024 to ₹5.12 Cr in 2025) and improved contribution margin from **2.6% to 7.1%**. Growth is healthy, but profit is thin and three problems leak money: **late deliveries** (only 73% on time), **stock-outs** (37% of cancellations) and **discounts and paid channels that cost more than they return**. At 2025 volumes, the actions below are sized at roughly **₹10 L a year of savings and extra margin, plus ₹23 L a year of extra revenue**.

| KPI | 2024 | 2025 | Change |
|---|---:|---:|---:|
| Net revenue | ₹2.03 Cr | ₹5.12 Cr | +152.1% |
| Delivered orders | 36,154 | 84,569 | +133.9% |
| Average order value | ₹561 | ₹605 | +₹44 |
| Contribution margin % | 2.57% | 7.09% | +4.5 pts |
| Contribution per order | ₹14.4 | ₹42.9 | ~3x |
| Active customers | 6,482 | 12,374 | +90.9% |

---

## Insight 1. Late deliveries cost ratings and repeat customers
- Network on-time rate is **73.4%** (target 85%). Average delivery takes 10.4 minutes.
- Late orders get **3.48 stars vs 4.44** for on-time orders. Even 1 to 3 minutes late drops the rating to 3.52.
- Customers whose **first order was late** repeat less (**76.9% vs 84.2%**) and place **2.5 fewer orders** over their lifetime (5.7 vs 8.2). 3,952 customers had a late first order.
- **Pune's Wakad and Hinjewadi stores** are on time only **45.8% and 50.9%** of the time in 2025, with cancellation rates of **7.2% and 6.5%** (network 3.7%). Their wide catchment (average 3+ km) also gives Pune the **lowest contribution per order (₹25.9 vs ₹34 to ₹43 elsewhere)**.

**Recommendations**
1. **Prioritise first orders:** route a customer's first order to the nearest free rider and show a live ETA. If half of late first orders were on time, that is about **4,900 extra lifetime orders** (3,952 × 50% × 2.5).
2. **Fix Pune:** shrink the Wakad and Hinjewadi delivery radius to 2.5 km and open one micro-store between them, or promise 15 minutes honestly for far addresses. Bringing their cancellation to network level recovers ~156 orders (≈ ₹0.95 L) a year, but the bigger win is ratings and retention.
3. **Add evening riders:** 39.7% of orders come 6 to 11 PM, when delivery is slowest.

## Insight 2. Stock-outs are the number one reason orders get cancelled
- 3.72% of orders are cancelled; **36.8% of cancellations are "item out of stock"**, far more than delivery delay (9.6%).
- Cancelled orders held **₹28.4 L of cart value** over two years; stock-out cancels alone were ₹7.3 L in 2025.

**Recommendation:** daily reorder alerts for the top 50 SKUs per store, using the store's last 14-day sales as the reorder point. **Halving stock-out cancels ≈ ₹3.6 L extra revenue a year** (1,191 cancels × 50% × ₹605 AOV).

## Insight 3. Two coupons lose money on every order
| Coupon | Orders (2 yrs) | Contribution per order |
|---|---:|---:|
| No coupon | 91,840 | +₹47.1 |
| NIMBLE10 (members) | 13,351 | +₹9.6 |
| NEW50 (first order) | 5,292 | +₹4.3 |
| FEST20 (festive) | 6,481 | **−₹22.2** |
| FLAT150 (paid ads) | 3,759 | **−₹48.5** |

- Festive months bring 21.4% of 2025 revenue but contribution margin falls to **5.5% in Oct to Nov vs 7.5%** in the rest of 2025.

**Recommendations**
1. Re-price **FLAT150 to ₹75 off above ₹599**: saves ≈ **₹1.9 L a year** (2,555 orders in 2025 × ₹75).
2. **Cap FEST20 at ₹60** instead of ₹100: saves ≈ **₹1.0 L** per festive season.
3. Track contribution per order (not only revenue) for every new campaign before scaling it.

## Insight 4. Influencer and Instagram customers do not pay back
| Channel | CAC | Contribution per customer so far | Value ÷ CAC |
|---|---:|---:|---:|
| Referral | ₹104 | ₹349 | 3.35x |
| Offline flyers | ₹143 | ₹237 | 1.66x |
| Google Ads | ₹226 | ₹210 | 0.93x |
| Instagram Ads | ₹297 | ₹182 | 0.61x |
| Influencer | ₹478 | ₹166 | 0.35x |

**Recommendation:** move half of the Influencer and Instagram budget (≈ ₹8.3 L over 2024-25, about ₹4 L a year) into the referral programme. Even if referral CAC doubles at higher volume, the same money would have brought ≈ **₹9.6 L more contribution over two years (≈ ₹4.8 L a year)**. Test it in two cities for one quarter first.

## Insight 5. A small loyal base drives half the revenue
- **NimblePass members are 17.1% of customers but 46.2% of revenue**, ordering 18.2 times vs 5.3 for non-members.
- RFM: **Champions (20% of customers) bring 49% of revenue.** **3,221 "At Risk" customers** (used to order often, gone quiet) hold 22% of revenue.
- 36.5% of customers generate 80% of revenue. Month-1 retention averages 55.6%, month-3 42.5%.

**Recommendations**
1. Offer a free first month of NimblePass to frequent non-members. Converting 5% of 2025's active non-members (≈ 500 people) adds ≈ **3,200 orders and ₹19.5 L revenue a year**.
2. Win-back campaign for At-Risk customers: a personalised "we miss you" offer on their usual category, capped so it stays contribution-positive.

## Insight 6. Big sellers are not the big earners
- **Staples are 26.1% of item revenue but earn only 9.6% gross margin.** Personal Care earns 32.2%, Household 29.4%.
- **Private label** (Nimble brands) earns **28.1% margin vs 17.0%** for other brands, but is only 16.9% of sales.
- **Fruits & Vegetables refunds are 6.5% of their revenue**, rising to **8.7% in monsoon** (5.2% rest of year).

**Recommendations**
1. Put private-label staples and personal care on the home screen and in "frequently bought together". **+5 pts private-label share ≈ ₹2.9 L more gross profit a year.**
2. Monsoon quality checks for fresh produce: smaller daily batches, crates with ventilation, and a photo check at packing.

## Insight 7. Tier-2 cities are the best margin growth
- Tier-2 cities went from ₹3.9 L (2024) to **₹56.4 L (2025)**, now 11% of revenue, with **higher contribution per order (₹40.3 vs ₹33.8 in Tier 1)** thanks to shorter distances and fewer coupons.
- Cash on delivery is 20.8% of Tier-2 orders and has a higher cancellation risk.

**Recommendation:** prioritise the next store openings in Tier-2 cities (Jaipur and Indore show the highest contribution per order) and nudge COD users to UPI with a small cashback.

---

## Action plan

| Priority | Action | Owner | KPI to watch | Estimated yearly impact |
|---|---|---|---|---|
| 1 | First-order priority routing | Operations | Repeat rate after first order | ~4,900 more lifetime orders |
| 2 | Stock-out reorder alerts | Supply chain | Stock-out cancellations | ₹3.6 L revenue |
| 3 | Re-price FLAT150, cap FEST20 | Growth | Contribution per coupon order | ₹2.9 L savings |
| 4 | Shift paid budget to referral | Marketing | Value ÷ CAC by channel | ₹4.8 L contribution |
| 5 | NimblePass conversion offer | Growth | Member share, orders per customer | ₹19.5 L revenue |
| 6 | Push private label | Category | Private-label share | ₹2.9 L gross profit |
| 7 | Fix Pune catchment | Operations | Store on-time %, cancel % | Ratings and retention |

## Limits of this analysis
- The data is synthetic, built to behave like a quick-commerce business, so the patterns are realistic but the numbers are not a real company's.
- Contribution margin is before store rent, staff and tech costs (not in the data).
- "Contribution per customer" is what customers have earned so far, so newer channels and cohorts look smaller than their true lifetime value.
- Impact estimates are simple sizing with stated assumptions; an A/B test should confirm each before rollout.
