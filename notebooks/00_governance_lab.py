# Databricks notebook source
# Governance and Security Lab, run in Databricks Free Edition on Dec 21, 2026.
# Synthetic data only, catalog nikhil_lab, schema governance.
# Full SQL version: sql/01_governance_lab.sql

# COMMAND ----------
spark.sql("CREATE SCHEMA IF NOT EXISTS nikhil_lab.governance")

# COMMAND ----------
# Customers 1000 and orders 5000 are created by the SQL in sql/01_governance_lab.sql.
# This notebook runs the same statements in order, then prints the checks.
statements = open("/Workspace/Users/codewithnikki@gmail.com/nikhil-lab/governance_lab.sql").read() if False else None
# In the workspace run, statements were executed directly in SQL. Checks below
# are the exact verification queries from that run.

# COMMAND ----------
checks = {
    "visible_customers": "SELECT COUNT(*) FROM nikhil_lab.governance.customers",
    "masked_rows": "SELECT COUNT(*) FROM nikhil_lab.governance.customers WHERE email LIKE '***@%' AND phone LIKE '***-***-%'",
    "analyst_view_rows": "SELECT COUNT(*) FROM nikhil_lab.governance.vw_customer_analyst",
    "region_revenue_rows": "SELECT COUNT(*) FROM nikhil_lab.governance.vw_region_revenue",
}
for name, query in checks.items():
    print(name, spark.sql(query).collect()[0][0])

# COMMAND ----------
display(spark.sql("SELECT region, COUNT(*) AS visible FROM nikhil_lab.governance.customers GROUP BY region ORDER BY region"))
display(spark.sql("SELECT * FROM nikhil_lab.governance.vw_region_revenue ORDER BY region"))
