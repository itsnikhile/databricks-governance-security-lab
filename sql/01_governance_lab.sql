-- Databricks Governance and Security Lab
-- Rerun Dec 21, 2026 in Databricks Free Edition, catalog nikhil_lab, schema governance.
-- Synthetic data only. Policies depend on who is asking: members of the
-- 'admins' account group see everything, everyone else sees East and South
-- standard-sensitivity customers with masked PII, and East/South orders only.
-- In this single-user workspace is_account_group_member('admins') returned
-- false, so the recorded output is the non-admin view. A true admin view
-- cannot be shown here, the simulation check at the end shows both branches.

CREATE SCHEMA IF NOT EXISTS nikhil_lab.governance;

-- 1. Synthetic customers: 1,000 rows, uneven regions by id range
--    East 400 (1-400), South 300 (401-700), West 200 (701-900), Central 100 (901-1000)
--    Restricted sensitivity every 10th customer.
CREATE OR REPLACE TABLE nikhil_lab.governance.customers AS
SELECT
  id AS customer_id,
  CONCAT('customer_', id) AS customer_name,
  CONCAT('customer', id, '@example.com') AS email,
  CONCAT('555-01', LPAD(CAST(id % 100 AS STRING), 2, '0')) AS phone,
  CASE WHEN id <= 400 THEN 'East'
       WHEN id <= 700 THEN 'South'
       WHEN id <= 900 THEN 'West'
       ELSE 'Central' END AS region,
  CASE WHEN id % 10 = 0 THEN 'restricted' ELSE 'standard' END AS sensitivity
FROM range(1, 1001) t(id);

-- 2. Synthetic orders: 5,000 rows, uneven regions by id % 10 weights
--    East 4/10, South 3/10, West 2/10, Central 1/10. Varied amounts.
--    Status: refunded when id % 7 = 0, cancelled when id % 11 = 0, else delivered.
CREATE OR REPLACE TABLE nikhil_lab.governance.orders AS
SELECT
  id AS order_id,
  1 + (id % 1000) AS customer_id,
  CASE WHEN id % 10 < 4 THEN 'East'
       WHEN id % 10 < 7 THEN 'South'
       WHEN id % 10 < 9 THEN 'West'
       ELSE 'Central' END AS region,
  CAST(23.50 + ((id * 7919) % 90000) / 100.0 AS DECIMAL(10,2)) AS amount,
  CASE WHEN id % 7 = 0 THEN 'refunded'
       WHEN id % 11 = 0 THEN 'cancelled'
       ELSE 'delivered' END AS order_status
FROM range(1, 5001) t(id);

-- 3. Identity-aware row filters. Admins see all rows. Non-admins see
--    East/South standard customers only, restricted customers are hidden,
--    and East/South orders only, so the revenue view cannot leak West/Central.
CREATE OR REPLACE FUNCTION nikhil_lab.governance.customer_filter(region STRING, sensitivity STRING)
RETURN is_account_group_member('admins')
    OR (region IN ('East', 'South') AND sensitivity = 'standard');

CREATE OR REPLACE FUNCTION nikhil_lab.governance.orders_filter(region STRING)
RETURN is_account_group_member('admins')
    OR region IN ('East', 'South');

ALTER TABLE nikhil_lab.governance.customers
SET ROW FILTER nikhil_lab.governance.customer_filter ON (region, sensitivity);

ALTER TABLE nikhil_lab.governance.orders
SET ROW FILTER nikhil_lab.governance.orders_filter ON (region);

-- 4. Identity-aware column masks. Admins see the real value, everyone
--    else sees the masked value.
CREATE OR REPLACE FUNCTION nikhil_lab.governance.mask_email(email STRING)
RETURN CASE WHEN is_account_group_member('admins') THEN email
            ELSE CONCAT('***@', SPLIT(email, '@')[1]) END;

CREATE OR REPLACE FUNCTION nikhil_lab.governance.mask_phone(phone STRING)
RETURN CASE WHEN is_account_group_member('admins') THEN phone
            ELSE CONCAT('***-***-', RIGHT(phone, 2)) END;

ALTER TABLE nikhil_lab.governance.customers
ALTER COLUMN email SET MASK nikhil_lab.governance.mask_email;

ALTER TABLE nikhil_lab.governance.customers
ALTER COLUMN phone SET MASK nikhil_lab.governance.mask_phone;

-- 5. Tags for classification and retention
ALTER TABLE nikhil_lab.governance.customers
SET TAGS ('pii' = 'true', 'domain' = 'customer', 'retention' = 'synthetic-lab');
ALTER TABLE nikhil_lab.governance.customers ALTER COLUMN email SET TAGS ('pii' = 'email');
ALTER TABLE nikhil_lab.governance.customers ALTER COLUMN phone SET TAGS ('pii' = 'phone');

-- 6. Analyst views. The orders row filter is what keeps West and Central
--    out of vw_region_revenue for non-admins, the view itself needs no
--    extra region predicate.
CREATE OR REPLACE VIEW nikhil_lab.governance.vw_customer_analyst AS
SELECT customer_id, region, sensitivity
FROM nikhil_lab.governance.customers;

CREATE OR REPLACE VIEW nikhil_lab.governance.vw_region_revenue AS
SELECT region, COUNT(*) AS delivered_orders,
       CAST(ROUND(SUM(amount), 2) AS DECIMAL(12,2)) AS recognized_revenue
FROM nikhil_lab.governance.orders
WHERE order_status = 'delivered'
GROUP BY region;

-- 7. Checks rerun Dec 21, 2026. is_account_group_member('admins') was
--    false, so this output is exactly what a non-admin sees.
SELECT current_user() AS current_user,
       is_account_group_member('admins') AS is_admin;
SELECT COUNT(*) AS visible_customers FROM nikhil_lab.governance.customers;
SELECT region, COUNT(*) AS visible FROM nikhil_lab.governance.customers
GROUP BY region ORDER BY region;
SELECT sensitivity, COUNT(*) AS visible FROM nikhil_lab.governance.customers
GROUP BY sensitivity;
SELECT COUNT(*) AS masked_rows FROM nikhil_lab.governance.customers
WHERE email LIKE '***@%' AND phone LIKE '***-***-%';
SELECT customer_id, email, phone, region FROM nikhil_lab.governance.customers
ORDER BY customer_id LIMIT 3;
SELECT COUNT(*) AS visible_orders FROM nikhil_lab.governance.orders;
SELECT COUNT(*) AS analyst_view_rows FROM nikhil_lab.governance.vw_customer_analyst;
SELECT * FROM nikhil_lab.governance.vw_region_revenue ORDER BY region;

-- 8. Policy branch simulation, because a true admin view cannot be shown
--    in a single-user workspace. This shows what each branch returns.
SELECT
  CASE WHEN true  THEN 'customer1@example.com'
       ELSE CONCAT('***@', SPLIT('customer1@example.com', '@')[1]) END AS admin_sees_email,
  CASE WHEN false THEN 'customer1@example.com'
       ELSE CONCAT('***@', SPLIT('customer1@example.com', '@')[1]) END AS non_admin_sees_email,
  CASE WHEN true  OR ('West' IN ('East','South') AND 'standard' = 'standard')
       THEN 'visible' ELSE 'hidden' END AS admin_sees_west_standard,
  CASE WHEN false OR ('West' IN ('East','South') AND 'standard' = 'standard')
       THEN 'visible' ELSE 'hidden' END AS non_admin_sees_west_standard,
  CASE WHEN false OR ('East' IN ('East','South') AND 'restricted' = 'standard')
       THEN 'visible' ELSE 'hidden' END AS non_admin_sees_east_restricted;

-- 9. Group grants for a real workspace. Documented only, not applied here
-- because this Free Edition workspace has a single user and no analyst groups.
-- GRANT USE CATALOG ON CATALOG nikhil_lab TO `data-analysts`;
-- GRANT USE SCHEMA ON SCHEMA nikhil_lab.governance TO `data-analysts`;
-- GRANT SELECT ON VIEW nikhil_lab.governance.vw_customer_analyst TO `data-analysts`;
-- GRANT SELECT ON VIEW nikhil_lab.governance.vw_region_revenue TO `data-analysts`;
-- No direct SELECT grant on the base tables for analysts. Row filters and
-- column masks stay in force for every principal the policy applies to.
