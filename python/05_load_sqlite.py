"""
05_load_sqlite.py
-----------------
Builds sql/nimblecart.db from sql/01_schema.sql and the cleaned CSVs, then runs
every query in sql/02_business_queries.sql and saves the results to
sql/query_results.md.
Run:  python python/05_load_sqlite.py
"""
from pathlib import Path
import re
import sqlite3
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "sql" / "nimblecart.db"
if DB.exists():
    DB.unlink()
con = sqlite3.connect(DB)
con.execute("PRAGMA foreign_keys = ON")
con.executescript((ROOT / "sql" / "01_schema.sql").read_text())
order = ["dim_date", "dim_stores", "dim_products", "dim_customers", "fact_orders", "fact_order_items",
         "fact_deliveries", "fact_refunds", "fact_marketing_spend"]
for t in order:
    df = pd.read_csv(ROOT / "data" / "cleaned" / f"{t}.csv")
    cols = [r[1] for r in con.execute(f"PRAGMA table_info({t})")]
    df[cols].to_sql(t, con, if_exists="append", index=False)
    print(f"loaded {t:22s} {len(df):>8,} rows")
con.commit()

sql = (ROOT / "sql" / "02_business_queries.sql").read_text()
blocks = re.split(r"\n(?=-- Q\d+)", sql)
out = ["# Query results", "", "Output of `sql/02_business_queries.sql` on SQLite (first 12 rows of each query).", ""]
for b in blocks:
    m = re.match(r"-- (Q\d+)\.?\s*(.*)", b.strip())
    if not m:
        continue
    q = b.strip()
    df = pd.read_sql_query(q, con)
    out += [f"## {m.group(1)}. {m.group(2)}", "", f"Rows returned: {len(df):,}", "", df.head(12).to_markdown(index=False, floatfmt=".2f"), ""]
    print(m.group(1), len(df), "rows")
(ROOT / "sql" / "query_results.md").write_text("\n".join(out))
con.close()
