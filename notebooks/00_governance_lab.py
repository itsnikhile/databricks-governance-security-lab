# Databricks notebook source
# Governance and Security Lab, rerun in Databricks Free Edition on Dec 21, 2026.
# Synthetic data only, catalog nikhil_lab, schema governance.
# Policies depend on who is asking: 'admins' group members see everything,
# everyone else sees East/South standard customers with masked PII and
# East/South orders only. In this single-user workspace
# is_account_group_member('admins') returned false, so the checks below print
# the non-admin view. Full SQL version: sql/01_governance_lab.sql

# COMMAND ----------
# This notebook actually runs the lab SQL, statement by statement.
STATEMENTS = [
    'CREATE SCHEMA IF NOT EXISTS nikhil_lab.governance',
    """CREATE OR REPLACE TABLE nikhil_lab.governance.customers AS
SELECT id AS customer_id, CONCAT('customer_', id) AS customer_name,
 CONCAT('customer', id, '@example.com') AS email,
 CONCAT('555-01', LPAD(CAST(id % 100 AS STRING), 2, '0')) AS phone,
 CASE WHEN id <= 400 THEN 'East' WHEN id <= 700 THEN 'South'
      WHEN id <= 900 THEN 'West' ELSE 'Central' END AS region,
 CASE WHEN id % 10 = 0 THEN 'restricted' ELSE 'standard' END AS sensitivity
FROM range(1, 1001) t(id)""",
    """CREATE OR REPLACE TABLE nikhil_lab.governance.orders AS
SELECT id AS order_id, 1 + (id % 1000) AS customer_id,
 CASE WHEN id % 10 < 4 THEN 'East' WHEN id % 10 < 7 THEN 'South'
      WHEN id % 10 < 9 THEN 'West' ELSE 'Central' END AS region,
 CAST(23.50 + ((id * 7919) % 90000) / 100.0 AS DECIMAL(10,2)) AS amount,
 CASE WHEN id % 7 = 0 THEN 'refunded' WHEN id % 11 = 0 THEN 'cancelled'
      ELSE 'delivered' END AS order_status
FROM range(1, 5001) t(id)""",
    """CREATE OR REPLACE FUNCTION nikhil_lab.governance.customer_filter(region STRING, sensitivity STRING)
RETURN is_account_group_member('admins')
    OR (region IN ('East', 'South') AND sensitivity = 'standard')""",
    """CREATE OR REPLACE FUNCTION nikhil_lab.governance.orders_filter(region STRING)
RETURN is_account_group_member('admins') OR region IN ('East', 'South')""",
    'ALTER TABLE nikhil_lab.governance.customers SET ROW FILTER nikhil_lab.governance.customer_filter ON (region, sensitivity)',
    'ALTER TABLE nikhil_lab.governance.orders SET ROW FILTER nikhil_lab.governance.orders_filter ON (region)',
    """CREATE OR REPLACE FUNCTION nikhil_lab.governance.mask_email(email STRING)
RETURN CASE WHEN is_account_group_member('admins') THEN email
            ELSE CONCAT('***@', SPLIT(email, '@')[1]) END""",
    """CREATE OR REPLACE FUNCTION nikhil_lab.governance.mask_phone(phone STRING)
RETURN CASE WHEN is_account_group_member('admins') THEN phone
            ELSE CONCAT('***-***-', RIGHT(phone, 2)) END""",
    'ALTER TABLE nikhil_lab.governance.customers ALTER COLUMN email SET MASK nikhil_lab.governance.mask_email',
    'ALTER TABLE nikhil_lab.governance.customers ALTER COLUMN phone SET MASK nikhil_lab.governance.mask_phone',
    "ALTER TABLE nikhil_lab.governance.customers SET TAGS ('pii' = 'true', 'domain' = 'customer', 'retention' = 'synthetic-lab')",
    "ALTER TABLE nikhil_lab.governance.customers ALTER COLUMN email SET TAGS ('pii' = 'email')",
    "ALTER TABLE nikhil_lab.governance.customers ALTER COLUMN phone SET TAGS ('pii' = 'phone')",
    """CREATE OR REPLACE VIEW nikhil_lab.governance.vw_customer_analyst AS
SELECT customer_id, region, sensitivity FROM nikhil_lab.governance.customers""",
    """CREATE OR REPLACE VIEW nikhil_lab.governance.vw_region_revenue AS
SELECT region, COUNT(*) AS delivered_orders,
 CAST(ROUND(SUM(amount), 2) AS DECIMAL(12,2)) AS recognized_revenue
FROM nikhil_lab.governance.orders WHERE order_status = 'delivered' GROUP BY region""",
]

for statement in STATEMENTS:
    spark.sql(statement)
print("lab statements executed:", len(STATEMENTS))

# COMMAND ----------
checks = {
    "is_admin": "SELECT is_account_group_member('admins')",
    "visible_customers": "SELECT COUNT(*) FROM nikhil_lab.governance.customers",
    "masked_rows": "SELECT COUNT(*) FROM nikhil_lab.governance.customers WHERE email LIKE '***@%' AND phone LIKE '***-***-%'",
    "visible_orders": "SELECT COUNT(*) FROM nikhil_lab.governance.orders",
    "analyst_view_rows": "SELECT COUNT(*) FROM nikhil_lab.governance.vw_customer_analyst",
    "region_revenue_rows": "SELECT COUNT(*) FROM nikhil_lab.governance.vw_region_revenue",
}
for name, query in checks.items():
    print(name, spark.sql(query).collect()[0][0])

# COMMAND ----------
display(spark.sql("SELECT region, COUNT(*) AS visible FROM nikhil_lab.governance.customers GROUP BY region ORDER BY region"))
display(spark.sql("SELECT * FROM nikhil_lab.governance.vw_region_revenue ORDER BY region"))
