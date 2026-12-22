# Runbook

## Run it again

1. Open Databricks SQL Editor on serverless compute.
2. Run `sql/01_governance_lab.sql` top to bottom, or run the notebook
   `notebooks/00_governance_lab.py`, which executes the same statements.
3. Compare check output with `results/databricks-run-2026-12-21.md`.
   In a workspace where you are not in the `admins` account group:
   visible customers 630, masked rows 630, visible orders 3,500,
   analyst view 630 rows, region revenue view East and South only.
   If you are an admin, you will see all 1,000 customers, real PII,
   all 5,000 orders, and all four regions. That difference is the policy
   working, check `is_account_group_member('admins')` first.

## What to check first if numbers differ

- Your admin group membership, it changes every number by design.
- Row filters still attached: `customer_filter` on customers,
  `orders_filter` on orders. Without the orders filter, the revenue
  view leaks West and Central totals.
- Masks still attached to email and phone columns.
- You are querying `nikhil_lab.governance`, not an older schema.

## Real workspace rollout

Create analyst and admin groups first, then uncomment the grant block at
the end of the SQL. Grant SELECT on views only, not on the base tables.
Test with a real analyst principal and a real admin principal before
calling it done. That multi-user test was not run in this single user
Free Edition workspace, where `is_account_group_member('admins')`
returned false and only the non-admin view could be recorded.
