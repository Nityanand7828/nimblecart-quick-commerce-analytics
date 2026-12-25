# Dashboard layout: page-by-page build spec

Canvas: 16:9 (1280 x 720 in Power BI). Page background `#F3F4F6`, white visual cards with 8 px rounded borders (set by the theme). The PNG previews in `dashboard/` show the target look.

**Every page** has the same top section:

| Element | Visual | Setting |
|---|---|---|
| Header band | Rectangle shape, colour `#0E3D7E`, full width, 60 px high | Title text box: "NimbleCart \| Quick-Commerce Performance Dashboard" (white, 18 pt bold) |
| Page navigation | 4 buttons (Insert > Buttons > Navigator > Page navigator) | Selected state underline `#F2A600` |
| Slicers | 5 dropdown slicers | `dim_date[year]`, `dim_stores[city_tier]`, `dim_stores[city]`, `dim_products[category]`, `dim_customers[is_nimblepass_member]`; sync them across all pages (View > Sync slicers) |

---

## Page 1. Executive Overview
Question it answers: *How big is the business, is it growing, and is it profitable?*

| # | Visual | Fields | Notes |
|---|---|---|---|
| 1-6 | Card (new) x 6 | `[Net Revenue]`, `[Delivered Orders]`, `[AOV]`, `[Contribution Margin %]`, `[Active Customers]`, `[On-time %]` | Reference label: `[YoY Arrow]` under revenue; target line text "target 85%" under on-time |
| 7 | Clustered column chart | X: `dim_date[year_month]`; Y: `[Net Revenue]` | Conditional colour rule: Oct and Nov = orange (`dim_date[season]` = "Festive") |
| 8 | Clustered bar chart | Y: `dim_stores[city]`; X: `[Net Revenue]`; Legend: `city_tier` | Data labels: % of grand total |
| 9 | Line chart | X: `year_month`; Y: `[Contribution Margin %]` | Add `[Revenue 3M Rolling Avg]` as a tooltip |
| 10 | Bar chart | Y: `dim_products[category]`; X: `[Item Revenue]` shown as % of total | Sort descending |
| 11 | Column chart | X: `dim_date[year]` (and a second visual by `city_tier`); Y: `[Contribution per Order]` | Data labels on |

## Page 2. Sales & Products
Question: *What sells, what earns margin, and when do customers order?*

| # | Visual | Fields | Notes |
|---|---|---|---|
| 1-6 | Cards | `[GMV]`, `[Gross Margin %]`, `[Private Label Share %]`, `[Units Sold]`, evening order share, `[Coupon Discount]` | |
| 7 | Bar chart | `category` vs `[Item Revenue]` | |
| 8 | Bar chart | `category` vs `[Item Gross Margin %]` | Constant line = overall gross margin |
| 9 | Matrix as heatmap | Rows: `dim_date[weekday]`; Columns: `fact_orders[order_hour]`; Values: `[Delivered Orders]` | Cell elements > Background colour > gradient `#EEF5FE` → `#0E3D7E` |
| 10 | Bar chart | `dim_products[product_name]` vs `[Item Revenue]` | Filter: Top N = 10 by `[Item Revenue]` |
| 11 | Column chart | `dim_products[is_private_label]` vs `[Item Gross Margin %]` | |
| 12 | Bar chart | `category` vs `[Refund Rate %]` | Conditional colour: > 2% orange |

## Page 3. Delivery Operations
Question: *Are we keeping the 10-minute promise, and what does a delay cost?*

| # | Visual | Fields | Notes |
|---|---|---|---|
| 1-6 | Cards | `[Avg Delivery Minutes]`, `[On-time %]`, `[Cancellation Rate %]`, `[Refund Rate %]`, `[Avg Rating]`, `[Repeat Rate - First Order Late]` | Show `[Repeat Rate - First Order On-time]` as the comparison label |
| 7 | Column chart | X: `dim_stores[store_name]` sorted by `[On-time %]`; Y: `[On-time %]` | Colour by field value `[On-time Bar Colour]`; constant line 85% |
| 8 | Histogram (column chart on binned `actual_delivery_minutes`, bin size 1) | Count of deliveries | Constant lines at 10 and 15 |
| 9 | Column chart | `[Rating On-time]`, `[Rating Late]` | |
| 10 | Bar chart | `fact_orders[cancellation_reason]` vs `[Cancelled Orders]` (% of column total) | Exclude "Not cancelled" |
| 11 | Bar chart | `store_name` vs `[Cancellation Rate %]` | Top N = 5; constant line = network rate |

Add a **drill-through** page "Store Detail" with `dim_stores[store_name]` as the drill-through field: monthly on-time %, delivery minutes by hour, ratings and cancellations for one store.

## Page 4. Customers & Marketing
Question: *Who comes back, which channels pay off, and do coupons make money?*

| # | Visual | Fields | Notes |
|---|---|---|---|
| 1-6 | Cards | Customers, month-1 retention, member share, `[Orders per Customer]` split by member, `[Marketing Spend]`, At-Risk customers (count where `RFM Segment` = "At Risk") | |
| 7 | Matrix as heatmap | Rows: `dim_customers[Cohort Month]`; Columns: months since first order; Values: retained customers % | Build the "months since first order" column in Power Query or import `outputs/cohort_retention.csv` |
| 8 | Clustered bar | `dim_customers[RFM Segment]` vs % of customers and % of revenue | |
| 9 | Bar chart | `fact_orders[coupon_code]` vs `[Contribution per Order]` | Negative values red |
| 10 | Clustered column | `dim_channel[acquisition_channel]` vs `[CAC]` and `[Contribution per Acquired Customer]` | Exclude Organic (no spend) |

## Interactivity checklist
- Slicers synced across pages; "Clear all slicers" button in the header.
- Tooltips: a report-page tooltip showing `[Net Revenue]`, `[Revenue YoY %]`, `[On-time %]` for any city or store.
- Bookmarks: "2025 only" and "Tier 2 only" views for the interview demo.
- Edit interactions so the cards do not cross-filter the heatmap.
