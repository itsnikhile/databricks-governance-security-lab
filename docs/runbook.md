# Runbook

## Run it again

1. Open Databricks SQL Editor on serverless compute.
2. Run `sql/01_governance_lab.sql` top to bottom.
3. Compare check output with `results/databricks-run-2026-12-21.md`.
   Visible customers 500, masked rows 500, analyst view 500 rows,
   region revenue view 4 rows.

## What to check first if numbers differ

- Row filter still attached to customers, function `region_filter`.
- Masks still attached to email and phone columns.
- You are querying `nikhil_lab.governance`, not an older schema.

## Real workspace rollout

Create analyst groups first, then uncomment the grant block at the end of
the SQL. Grant SELECT on views only, not on the customers table. Test with
a real analyst principal before calling it done. That multi-user test was
not run in this single user Free Edition workspace.
