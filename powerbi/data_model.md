# Power BI data model and build guide

This guide rebuilds the NimbleCart report in **Power BI Desktop** (free) from the cleaned CSVs in `data/cleaned/`. Time needed: about 2 to 3 hours the first time.

## 1. Star schema

```
                         dim_date (date)
                              │ 1
                              │
                              ▼ *
 dim_customers (customer_id) 1 ──► * fact_orders (order_id) * ◄── 1 dim_stores (store_id)
        ▲ *                          │ 1        │ 1        │ 1
        │                            ▼ *        ▼ 1        ▼ *
     1  │                  fact_order_items  fact_deliveries  fact_refunds
  dim_channel                        │ *                      │ *
     1  │                            ▼ 1                      ▼ 1
        ▼ *                     dim_products ◄────────────────┘
 fact_marketing_spend (channel, campaign_month ──► dim_date)
```

| From (many side) | To (one side) | Cardinality | Filter direction |
|---|---|---|---|
| fact_orders[order_date] | dim_date[date] | Many to one | Single |
| fact_orders[store_id] | dim_stores[store_id] | Many to one | Single |
| fact_orders[customer_id] | dim_customers[customer_id] | Many to one | Single |
| fact_order_items[order_id] | fact_orders[order_id] | Many to one | Single |
| fact_order_items[product_id] | dim_products[product_id] | Many to one | Single |
| fact_deliveries[order_id] | fact_orders[order_id] | One to one | Both |
| fact_refunds[order_id] | fact_orders[order_id] | Many to one | Single |
| fact_refunds[product_id] | dim_products[product_id] | Many to one | Single |
| fact_marketing_spend[campaign_month] | dim_date[date] | Many to one | Single |
| fact_marketing_spend[channel] | dim_channel[acquisition_channel] | Many to one | Single |
| dim_customers[acquisition_channel] | dim_channel[acquisition_channel] | Many to one | Single |

Why a star schema: each fact table holds events (orders, items, deliveries, refunds, spend) and each dimension holds descriptions (who, where, what, when). Filters flow from dimensions to facts, which keeps DAX simple and fast.

## 2. Power Query steps (Transform data)

The heavy cleaning is already done in Python (`python/02_clean_data.py`), so Power Query only sets types:

1. **Get data > Text/CSV**, load all nine files from `data/cleaned/`.
2. Set data types: dates (`order_date`, `signup_date`, `open_date`, `date`, `refund_date`, `campaign_month`) as **Date**; `order_datetime` as **Date/Time**; all `_inr` columns as **Fixed decimal number**; counts as **Whole number**.
3. In `fact_orders`, check that `order_status` has only Delivered and Cancelled (Column distribution).
4. Rename the query names to match the table names above. Close & Apply.

If an interviewer asks "could you have cleaned in Power Query instead?": yes. The same steps map to Trim, Replace Values, Remove Duplicates, Change Type with Locale (for dd/mm/yyyy dates) and Conditional Column. Python was used so the cleaning is versioned and repeatable.

## 3. Model settings

1. Select `dim_date` > Table tools > **Mark as date table** > column `date`.
2. Sort `dim_date[month_name]` by `month_num` (Column tools > Sort by column).
3. Create the calculated table `dim_channel` (code at the end of `dax_measures.dax`) and add its two relationships.
4. Create an empty table `_Measures` (Home > Enter data), paste the measures from `dax_measures.dax`, and set Display folders: Sales, Profitability, Time Intelligence, Delivery, Customers, Marketing.
5. Hide technical columns (IDs, costs) from Report view to keep the field list clean.
6. Formats: currency measures `₹#,##0`; percentages `0.0%`; AOV `₹#,##0.0`.

## 4. Expected values (all filters cleared)

Use these to check your rebuild. If a card shows something different, a relationship or filter is wrong.

| Measure | Expected |
|---|---|
| Net Revenue | ₹7,14,65,145 (₹7.15 Cr) |
| GMV | ₹7,30,11,634 |
| Delivered Orders | 1,20,723 |
| AOV | ₹592.0 |
| Gross Margin % | 16.45% |
| Contribution Margin % | 5.80% |
| Cancellation Rate % | 3.72% |
| On-time % | 73.4% |
| Avg Delivery Minutes | 10.4 |
| Avg Rating | 4.19 |
| Revenue YoY % (Year = 2025) | +152.1% |
| Refund Rate % | 1.77% |
| Private Label Share % | 16.9% |
| Member Revenue Share % | 46.2% |
| Marketing Spend | ₹27,61,090 |

## 5. Theme

Import `powerbi/nimblecart_theme.json` (View > Themes > Browse for themes). It sets the colour order used in the mockups: blue, orange, aqua, yellow, magenta, green, violet, red, and Arial-style Segoe UI text.

## 6. Publishing

Save as `NimbleCart_Dashboard.pbix` in the `powerbi/` folder and push it to GitHub. You can also publish to the Power BI service and add screenshots of your own build to `dashboard/`.
