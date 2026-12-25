-- =====================================================================
-- NimbleCart Quick-Commerce Analytics  |  01_schema.sql
-- Star schema: 4 dimension tables + 5 fact tables (SQLite syntax;
-- works in MySQL/PostgreSQL with minor type changes).
-- =====================================================================
DROP TABLE IF EXISTS fact_refunds;
DROP TABLE IF EXISTS fact_deliveries;
DROP TABLE IF EXISTS fact_order_items;
DROP TABLE IF EXISTS fact_orders;
DROP TABLE IF EXISTS fact_marketing_spend;
DROP TABLE IF EXISTS dim_customers;
DROP TABLE IF EXISTS dim_products;
DROP TABLE IF EXISTS dim_stores;
DROP TABLE IF EXISTS dim_date;

CREATE TABLE dim_date (
    date        DATE PRIMARY KEY,
    year        INTEGER,
    quarter     TEXT,
    month_num   INTEGER,
    month_name  TEXT,
    year_month  TEXT,
    weekday     TEXT,
    is_weekend  TEXT,
    season      TEXT
);

CREATE TABLE dim_stores (
    store_id    TEXT PRIMARY KEY,
    store_name  TEXT NOT NULL,
    city        TEXT NOT NULL,
    locality    TEXT,
    state       TEXT,
    city_tier   TEXT CHECK (city_tier IN ('Tier 1','Tier 2')),
    open_date   DATE,
    area_sqft   INTEGER
);

CREATE TABLE dim_products (
    product_id        TEXT PRIMARY KEY,
    product_name      TEXT NOT NULL,
    category          TEXT NOT NULL,
    sub_category      TEXT,
    brand             TEXT,
    is_private_label  TEXT,
    mrp_inr           REAL,
    cost_price_inr    REAL
);

CREATE TABLE dim_customers (
    customer_id           TEXT PRIMARY KEY,
    signup_date           DATE,
    home_store_id         TEXT REFERENCES dim_stores(store_id),
    city                  TEXT,
    age                   INTEGER,
    gender                TEXT,
    acquisition_channel   TEXT,
    is_nimblepass_member  TEXT,
    age_group             TEXT
);

CREATE TABLE fact_orders (
    order_id                 TEXT PRIMARY KEY,
    customer_id              TEXT REFERENCES dim_customers(customer_id),
    store_id                 TEXT REFERENCES dim_stores(store_id),
    order_datetime           TIMESTAMP,
    platform                 TEXT,
    payment_method           TEXT,
    coupon_code              TEXT,
    coupon_discount_inr      REAL,
    delivery_fee_inr         REAL,
    order_status             TEXT CHECK (order_status IN ('Delivered','Cancelled')),
    cancellation_reason      TEXT,
    gross_item_value_inr     REAL,
    cogs_inr                 REAL,
    items_count              INTEGER,
    refund_amount_inr        REAL,
    net_revenue_inr          REAL,
    gross_profit_inr         REAL,
    delivery_cost_inr        REAL,
    payment_gateway_fee_inr  REAL,
    contribution_margin_inr  REAL,
    order_date               DATE REFERENCES dim_date(date),
    order_hour               INTEGER,
    customer_order_seq       INTEGER,
    is_first_order           TEXT
);

CREATE TABLE fact_order_items (
    order_item_id   INTEGER PRIMARY KEY,
    order_id        TEXT REFERENCES fact_orders(order_id),
    product_id      TEXT REFERENCES dim_products(product_id),
    quantity        INTEGER CHECK (quantity > 0),
    unit_price_inr  REAL,
    line_total_inr  REAL,
    line_cost_inr   REAL
);

CREATE TABLE fact_deliveries (
    order_id                 TEXT PRIMARY KEY REFERENCES fact_orders(order_id),
    rider_id                 TEXT,
    distance_km              REAL,
    promised_minutes         INTEGER,
    actual_delivery_minutes  REAL,
    customer_rating          REAL,
    rider_payout_inr         REAL,
    is_on_time               REAL,
    delay_minutes            REAL
);

CREATE TABLE fact_refunds (
    refund_id          TEXT PRIMARY KEY,
    order_id           TEXT REFERENCES fact_orders(order_id),
    product_id         TEXT REFERENCES dim_products(product_id),
    refund_reason      TEXT,
    refund_amount_inr  REAL,
    refund_date        DATE
);

CREATE TABLE fact_marketing_spend (
    campaign_id     TEXT PRIMARY KEY,
    campaign_month  DATE,
    city            TEXT,
    channel         TEXT,
    campaign_name   TEXT,
    spend_inr       REAL,
    impressions     INTEGER,
    clicks          INTEGER
);

CREATE INDEX idx_orders_customer ON fact_orders(customer_id);
CREATE INDEX idx_orders_store    ON fact_orders(store_id);
CREATE INDEX idx_orders_date     ON fact_orders(order_date);
CREATE INDEX idx_items_order     ON fact_order_items(order_id);
CREATE INDEX idx_items_product   ON fact_order_items(product_id);
