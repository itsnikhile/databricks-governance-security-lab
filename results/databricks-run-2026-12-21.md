# Databricks run, Dec 21, 2026

Databricks Free Edition, catalog `nikhil_lab`, schema `governance`.
Synthetic data only. This is a single user workspace, so group grants are
documented in the SQL for a real workspace and were not applied to real
groups here. Row filter and column masks were applied and checked live.

## Data created

- Customers: 1,000 synthetic
- Orders: 5,000 synthetic
- Delivered orders: 4,000
- Recognized revenue: 1,570,000.00
- Each region: 1,000 delivered orders, 392,500.00 revenue

## Row filter check

Function `region_filter` allows East and South, applied to customers.

- Visible customers: 500
- East visible: 250
- South visible: 250
- West visible: 0
- Central visible: 0

## Column mask check

Functions `mask_email` and `mask_phone` applied to customers.

- Masked rows: 500
- Sample email: `***@example.com`
- Sample phone: `***-***-01`

## Sensitivity visible through policy

- Standard: 450
- Restricted: 50

## Tags

- Table tags: pii true, domain retail, retention synthetic-lab
- Email column tag: pii email
- Phone column tag: pii phone

## Views

- `vw_customer_analyst`: 500 rows
- `vw_region_revenue`: 4 rows

## Not run

- Group grants applied to real analyst groups
- Multi-user access test with separate principals
