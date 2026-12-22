# Databricks Governance and Security Lab

Unity Catalog governance, checked with real queries instead of a feature list.
Identity-aware row filters, column masks, tags, and analyst views on uneven
synthetic retail data, rerun in Databricks Free Edition on Dec 21, 2026.

![Architecture](docs/assets/architecture-v3.gif)

![Measured results](docs/assets/results-visual.gif)

## Status, stated plainly

- Databricks rerun: SQL executed Dec 21, 2026 in catalog `nikhil_lab`,
  schema `governance`, synthetic data only. Exact output in
  `results/databricks-run-2026-12-21.md`.
- Policies depend on who is asking. Members of the `admins` account group
  see all rows and real PII. Everyone else sees East and South
  standard-sensitivity customers with masked PII, and East and South orders
  only. Restricted customers are hidden from non-admins.
- Single user Free Edition workspace. `is_account_group_member('admins')`
  returned false for the current user, so every number below is the
  non-admin view, exactly what an analyst would see. A true admin view
  cannot be shown in a single-user workspace, so the SQL records a CASE
  simulation of both policy branches instead of claiming one.
- Group grants for analyst teams are documented in the SQL for a real
  workspace, not applied to real groups here.
- Not run yet: multi-user access test with separate principals.

## What the rerun measured, non-admin view

| Check | Databricks result |
|---|---|
| `is_account_group_member('admins')` | false |
| Customers created | 1,000, East 400, South 300, West 200, Central 100 |
| Visible customers after row filter | 630, East 360 and South 270 |
| West and Central visible | 0 |
| Sensitivity visible | standard 630, restricted 0 |
| Masked rows | 630 of 630 visible |
| Sample masked email | ***@example.com |
| Orders created | 5,000, varied amounts, uneven regions |
| Visible orders after row filter | 3,500, East and South only |
| Region revenue view | East 1,557 delivered, 738,645.86 |
| Region revenue view | South 1,169 delivered, 551,965.24 |
| West and Central in revenue view | absent, no leak |
| Analyst view rows | 630 |

## Design decisions

- Row filters live on the tables, not in each query. `customer_filter`
  checks `is_account_group_member('admins')` first, then region and
  sensitivity, so West, Central, and restricted rows never reach a
  non-admin. `orders_filter` applies the same identity check to orders,
  which is what stops the revenue view leaking West and Central totals.
- Masks live on the columns and check identity too. Admins see the real
  email and phone. Non-admins keep only the email domain and the last two
  phone digits, enough for support hints without full PII.
- Sensitivity is a policy input, not just a label. Restricted customers
  are hidden from non-admins even in allowed regions.
- Tags carry classification. Table tagged pii, domain, and retention.
  Email and phone columns tagged as PII, so discovery tools can find them.
- Analysts get views, not the base tables. Grants in the SQL give SELECT
  on views only. In a real workspace, test with an analyst principal
  before calling access done.
- Data is uneven on purpose. Equal regions and equal amounts would let a
  broken filter or a leaking view still produce plausible numbers.

## Repo map

- `sql/01_governance_lab.sql`: full reproducible SQL, checks, simulation, grant block
- `notebooks/00_governance_lab.py`: notebook that runs the same SQL statements
- `results/`: exact rerun output, markdown and JSON
- `tests/test_policy_logic.py`: local policy logic tests for CI
- `scripts/make_results_visual.py`: regenerates the results visual
- `scripts/make_architecture_v3.py`: regenerates the architecture visual
- `docs/runbook.md`: rerun and rollout steps

## Author

Nikhil E, Senior AI and Data Engineer.
Databricks Certified Data Engineer Professional:
https://credentials.databricks.com/a89a9c2b-e152-4672-9576-d176e17a6712

is_account_group_member('admins') returned false in this workspace, because Free Edition has no account-level admins group, so the run shows the restricted view only. The privileged branch wasn't exercised.

Forced-branch check, recorded Dec 21, 2026: CASE WHEN true returned customer1@example.com and 555-0101. CASE WHEN false returned ***@example.com and ***-***-01. This tests mask logic only, it does not prove a real admin session.
