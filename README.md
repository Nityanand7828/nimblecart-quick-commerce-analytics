# NimbleCart: Quick-Commerce Sales & Delivery Analytics

**End-to-end data analyst project | Python · SQL · Excel · Power BI (DAX)**

NimbleCart is a fictional 10-minute grocery delivery company with **31 dark stores in 12 Indian cities**. Its revenue grew **152% in a year**, but profit is thin. I analysed **1.25 lakh orders (Jan 2024 to Dec 2025)** to answer one question for leadership:

> **Where is growth coming from, what is hurting profit, and what should we fix first?**

![Executive overview](dashboard/page1_executive_overview.png)

> **Data note:** the dataset is **synthetic**. I generated it with Python so it behaves like a real quick-commerce business (festive peaks, delivery delays, stock-outs, coupons, Tier-2 expansion) and then deliberately added real-world data problems to clean. No real company's data is used.

---

## Key results

| | |
|---|---|
| **Net revenue** | ₹7.15 Cr over 2 years, **+152% YoY** in 2025 |
| **Contribution margin** | improved from **2.6% to 7.1%** (₹14 → ₹43 per order) |
| **On-time delivery** | **73.4%** vs an 85% target; two Pune stores below 51% |
| **Biggest leak** | late first order → repeat rate falls from **84% to 77%**, 2.5 fewer lifetime orders |
| **Cancellations** | **37%** caused by stock-outs, not delivery delay |
| **Coupons** | FLAT150 and FEST20 **lose ₹49 and ₹22 on every order** |
| **Marketing** | Referral returns **3.4x** its acquisition cost; Influencer only **0.35x** |
| **Loyalty** | NimblePass members are **17% of customers but 46% of revenue** |

Full write-up: **[docs/insights_and_recommendations.md](docs/insights_and_recommendations.md)**. Sized actions add up to roughly **₹10 L a year of savings and margin plus ₹23 L of extra revenue**.

---

## What I did

| Step | Tools | Output |
|---|---|---|
| 1. Built a realistic dataset: 8 related tables, 1.25 L orders, 3.9 L order lines | Python (NumPy, pandas) | `python/01_generate_data.py`, [`data/sample/`](data/sample/) |
| 2. Cleaned the data: 1,505 duplicate orders, 5,016 mixed-format dates, 906 city spellings, impossible ages, ratings and delivery times | pandas | `python/02_clean_data.py`, [cleaning log](docs/data_cleaning_log.md) |
| 3. Modelled a star schema and answered 16 business questions | SQL (CTEs, joins, window functions) | [`sql/`](sql/), [query results](sql/query_results.md) |
| 4. Exploratory analysis: trends, cohorts, RFM segments, CAC | pandas, Matplotlib, Jupyter | [`notebooks/NimbleCart_EDA.ipynb`](notebooks/NimbleCart_EDA.ipynb) |
| 5. Formula-driven MIS report with an interactive store lookup | Excel (SUMIFS, INDEX/MATCH, data validation, conditional formatting, charts) | [`excel/NimbleCart_MIS_Report.xlsx`](excel/NimbleCart_MIS_Report.xlsx) |
| 6. 4-page dashboard with 60+ DAX measures | Power BI, DAX | [`powerbi/`](powerbi/), [`dashboard/`](dashboard/) |
| 7. Insights and a prioritised action plan | | [`docs/`](docs/) |

## Dashboard pages

| Sales & Products | Delivery Operations |
|---|---|
| ![](dashboard/page2_sales_products.png) | ![](dashboard/page3_delivery_operations.png) |

![Customers & Marketing](dashboard/page4_customers_marketing.png)

The previews are rendered from the data with Python. The Power BI build (model, every DAX measure, page-by-page visual spec and the expected value of each KPI) is documented in [`powerbi/`](powerbi/).

## Data model

```
dim_date ─┐            ┌─ dim_stores
dim_customers ─► fact_orders ◄─┘
                 │      │       │
     fact_order_items  fact_deliveries  fact_refunds ─► dim_products
fact_marketing_spend ─► dim_date, dim_channel
```
Details: [data dictionary](docs/data_dictionary.md) · [Power BI model](powerbi/data_model.md)

## Sample SQL (window functions)

```sql
-- Top 3 products by revenue inside every category
WITH product_sales AS (
    SELECT p.category, p.product_name, ROUND(SUM(i.line_total_inr), 0) AS revenue
    FROM fact_order_items i
    JOIN fact_orders  o ON o.order_id = i.order_id AND o.order_status = 'Delivered'
    JOIN dim_products p ON p.product_id = i.product_id
    GROUP BY p.category, p.product_name
)
SELECT * FROM (
    SELECT *, ROW_NUMBER() OVER (PARTITION BY category ORDER BY revenue DESC) AS rn
    FROM product_sales
) WHERE rn <= 3;
```

## Sample DAX

```DAX
Revenue YoY % =
DIVIDE ( [Net Revenue] - [Revenue PY], [Revenue PY] )

Repeat Rate - First Order Late =
VAR LateOrders = CALCULATETABLE ( VALUES ( fact_deliveries[order_id] ), fact_deliveries[is_on_time] = 0, ALL ( dim_date ) )
VAR Customers  = CALCULATETABLE ( VALUES ( fact_orders[customer_id] ), fact_orders[is_first_order] = "Yes",
                                  TREATAS ( LateOrders, fact_orders[order_id] ), ALL ( dim_date ) )
RETURN DIVIDE ( COUNTROWS ( FILTER ( Customers, CALCULATE ( [Delivered Orders], ALL ( dim_date ) ) >= 2 ) ),
                COUNTROWS ( Customers ) )
```

## How to run it

```bash
pip install -r requirements.txt
python run_all.py          # generates data, cleans, analyses, builds charts, SQLite DB and Excel report
```
Everything is seeded (`SEED = 42`), so you get the same numbers every time. Then open `powerbi/data_model.md` to build the Power BI report from `data/cleaned/`.

> The full raw and cleaned tables (about 77 MB) are not stored in the repo. `run_all.py` rebuilds them exactly, and [`data/sample/`](data/sample/) shows the first 30 rows of every cleaned table.

## Repository structure

```
├── data/
│   └── sample/       first 30 rows of the 9 cleaned tables (full data is rebuilt by run_all.py)
├── python/           01 generate → 02 clean → 03 analyse → 04 charts → 05 SQL → 06 Excel → 07 impact
├── sql/              schema, 16 business queries, results
├── notebooks/        EDA notebook (run it to see the charts)
├── excel/            MIS report (formulas, lookup, charts)
├── powerbi/          DAX measures, data model, page layout, theme
├── dashboard/        dashboard page previews (PNG)
├── outputs/          KPI summary and analysis tables (CSV/JSON)
└── docs/             insights, cleaning log, data dictionary
```

## Skills shown
Data generation and simulation · data cleaning and validation · star-schema modelling · SQL (CTEs, window functions, NTILE, running totals) · cohort and RFM analysis · unit economics (contribution margin, CAC) · Excel MIS reporting · Power BI and DAX (time intelligence, TREATAS, RANKX) · storytelling with data

---
*Built by Sundeep Chakravarty as a portfolio project.*
