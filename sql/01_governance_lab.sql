-- Databricks Governance and Security Lab
-- Run Dec 21, 2026 in Databricks Free Edition, catalog nikhil_lab, schema governance.
-- Synthetic data only. Single user workspace, so group grants at the end are
-- documented for a real workspace and were not applied to real groups here.

CREATE SCHEMA IF NOT EXISTS nikhil_lab.governance;

-- 1. Synthetic customers: 1000 rows, 250 per region, 50 restricted in East/South view
CREATE OR REPLACE TABLE nikhil_lab.governance.customers AS
SELECT
  id AS customer_id,
  CONCAT('customer', id, '@example.com') AS email,
  CONCAT('555-01', LPAD(CAST(id % 100 AS STRING), 2, '0')) AS phone,
  CASE id % 4 WHEN 0 THEN 'East' WHEN 1 THEN 'South' WHEN 2 THEN 'West' ELSE 'Central' END AS region,
  CASE WHEN id % 10 = 0 THEN 'restricted' ELSE 'standard' END AS sensitivity
FROM range(1, 1001);

-- 2. Synthetic orders: 5000 rows, 4000 delivered, revenue 1,570,000.00
CREATE OR REPLACE TABLE nikhil_lab.governance.orders AS
SELECT
  id AS order_id,
  ((id - 1) % 1000) + 1 AS customer_id,
  CASE id % 4 WHEN 0 THEN 'East' WHEN 1 THEN 'South' WHEN 2 THEN 'West' ELSE 'Central' END AS region,
  CASE WHEN id % 5 = 0 THEN 'placed' ELSE 'delivered' END AS order_status,
  CAST(392.50 AS DECIMAL(10,2)) AS net_amount
FROM range(1, 5001);

-- 3. Row filter: only East and South rows are visible through the policy
CREATE OR REPLACE FUNCTION nikhil_lab.governance.region_filter(region STRING)
RETURN region IN ('East', 'South');

ALTER TABLE nikhil_lab.governance.customers
SET ROW FILTER nikhil_lab.governance.region_filter ON (region);

-- 4. Column masks for PII
CREATE OR REPLACE FUNCTION nikhil_lab.governance.mask_email(email STRING)
RETURN CONCAT('***@', SPLIT(email, '@')[1]);

CREATE OR REPLACE FUNCTION nikhil_lab.governance.mask_phone(phone STRING)
RETURN CONCAT('***-***-', RIGHT(phone, 2));

ALTER TABLE nikhil_lab.governance.customers
ALTER COLUMN email SET MASK nikhil_lab.governance.mask_email;

ALTER TABLE nikhil_lab.governance.customers
ALTER COLUMN phone SET MASK nikhil_lab.governance.mask_phone;

-- 5. Tags for classification and retention
ALTER TABLE nikhil_lab.governance.customers
SET TAGS ('pii' = 'true', 'domain' = 'retail', 'retention' = 'synthetic-lab');
ALTER TABLE nikhil_lab.governance.customers ALTER COLUMN email SET TAGS ('pii' = 'email');
ALTER TABLE nikhil_lab.governance.customers ALTER COLUMN phone SET TAGS ('pii' = 'phone');

-- 6. Analyst views
CREATE OR REPLACE VIEW nikhil_lab.governance.vw_customer_analyst AS
SELECT customer_id, email, phone, region, sensitivity
FROM nikhil_lab.governance.customers;

CREATE OR REPLACE VIEW nikhil_lab.governance.vw_region_revenue AS
SELECT region, COUNT(*) AS delivered_orders, SUM(net_amount) AS recognized_revenue
FROM nikhil_lab.governance.orders
WHERE order_status = 'delivered'
GROUP BY region;

-- 7. Checks run Dec 21, 2026, exact output in results/databricks-run-2026-12-21.md
SELECT COUNT(*) AS visible_customers FROM nikhil_lab.governance.customers;
SELECT region, COUNT(*) AS visible FROM nikhil_lab.governance.customers GROUP BY region;
SELECT COUNT(*) AS masked_rows FROM nikhil_lab.governance.customers
WHERE email LIKE '***@%' AND phone LIKE '***-***-%';
SELECT sensitivity, COUNT(*) AS visible FROM nikhil_lab.governance.customers GROUP BY sensitivity;
SELECT * FROM nikhil_lab.governance.vw_region_revenue ORDER BY region;

-- 8. Group grants for a real workspace. Documented only, not applied here
-- because this Free Edition workspace has a single user and no analyst groups.
-- GRANT USE CATALOG ON CATALOG nikhil_lab TO `data-analysts`;
-- GRANT USE SCHEMA ON SCHEMA nikhil_lab.governance TO `data-analysts`;
-- GRANT SELECT ON VIEW nikhil_lab.governance.vw_customer_analyst TO `data-analysts`;
-- GRANT SELECT ON VIEW nikhil_lab.governance.vw_region_revenue TO `data-analysts`;
-- No direct SELECT grant on the customers table for analysts. The row filter
-- and column masks stay in force for every principal the policy applies to.
