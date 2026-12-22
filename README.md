# Databricks Governance and Security Lab

Unity Catalog governance, checked with real queries instead of a feature list.
Row filters, column masks, tags, and analyst views on synthetic retail data,
run in Databricks Free Edition on Dec 21, 2026.

![Architecture](docs/assets/architecture-v3.gif)

![Measured results](docs/assets/results-visual.gif)

![Measured results](docs/assets/results-visual.png)

## Status, stated plainly

- Databricks run: SQL executed Dec 21, 2026 in catalog `nikhil_lab`,
  schema `governance`, synthetic data only. Exact output in
  `results/databricks-run-2026-12-21.md`.
- Single user Free Edition workspace. Row filter and column masks were
  applied and checked live. Group grants for analyst teams are documented
  in the SQL for a real workspace, not applied to real groups here.
- Not run yet: multi-user access test with separate principals.

## What the run measured

| Check | Databricks result |
|---|---|
| Customers created | 1,000 synthetic |
| Orders created | 5,000 synthetic |
| Delivered orders | 4,000 |
| Recognized revenue | 1,570,000.00 |
| Revenue per region | 1,000 delivered orders, 392,500.00 each |
| Visible customers after row filter | 500, East 250 and South 250 |
| West and Central visible | 0 and 0 |
| Masked rows | 500 |
| Sample masked email | ***@example.com |
| Sample masked phone | ***-***-01 |
| Sensitivity visible | standard 450, restricted 50 |
| Analyst view rows | 500 |
| Region revenue view rows | 4 |

## Design decisions

- Row filter lives on the table, not in each query. `region_filter` allows
  East and South, so West and Central rows never reach the analyst.
- Masks live on the columns. Email keeps only the domain, phone keeps only
  the last two digits, so support work still has a hint without full PII.
- Tags carry classification. Table tagged pii, domain, and retention.
  Email and phone columns tagged as PII, so discovery tools can find them.
- Analysts get views, not the base table. Grants in the SQL give SELECT on
  views only. In a real workspace, test with an analyst principal before
  calling access done.

## Repo map

- `sql/01_governance_lab.sql`: full reproducible SQL, checks, grant block
- `notebooks/00_governance_lab.py`: notebook version of the checks
- `results/`: exact run output, markdown and JSON
- `tests/test_policy_logic.py`: local policy logic tests for CI
- `scripts/make_results_visual.py`: regenerates the visuals
- `docs/runbook.md`: rerun and rollout steps

## Author

Nikhil E, Senior AI and Data Engineer.
Databricks Certified Data Engineer Professional:
https://credentials.databricks.com/a89a9c2b-e152-4672-9576-d176e17a6712
