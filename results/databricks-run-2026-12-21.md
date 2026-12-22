# Databricks rerun, Dec 21, 2026

Databricks Free Edition, catalog `nikhil_lab`, schema `governance`.
Synthetic data only. Policies are identity-aware: `admins` group members
see everything, everyone else sees East/South standard customers with
masked PII and East/South orders only.

`is_account_group_member('admins')` returned **false** for the current
user in this single-user workspace, so the output below is the non-admin
view. A true admin view cannot be shown here. The SQL includes a CASE
simulation of both branches, recorded at the end, instead of claiming an
admin screenshot. Group grants are documented in the SQL for a real
workspace and were not applied to real groups.

## Data created

- Customers: 1,000 synthetic, uneven regions, East 400, South 300,
  West 200, Central 100. Restricted sensitivity every 10th customer.
- Orders: 5,000 synthetic, uneven regions by weight, East 4/10,
  South 3/10, West 2/10, Central 1/10, varied amounts
  `23.50 + ((id * 7919) % 90000) / 100`, refunded when `id % 7 = 0`,
  cancelled when `id % 11 = 0`, else delivered.

## Customer row filter check, non-admin

Function `customer_filter(region, sensitivity)` returns
`is_account_group_member('admins') OR (region IN ('East','South') AND
sensitivity = 'standard')`, applied to customers.

- Visible customers: 630
- East visible: 360
- South visible: 270
- West visible: 0
- Central visible: 0
- Sensitivity visible: standard 630, restricted 0

## Column mask check, non-admin

Functions `mask_email` and `mask_phone` return the real value for admins
and the masked value otherwise, applied to customers.

- Masked rows: 630 of 630 visible
- Sample email: `***@example.com`

## Orders row filter and revenue view, non-admin

Function `orders_filter(region)` returns
`is_account_group_member('admins') OR region IN ('East','South')`,
applied to orders, so `vw_region_revenue` cannot leak West or Central.

- Visible orders: 3,500
- `vw_region_revenue` East: 1,557 delivered orders, 738,645.86
- `vw_region_revenue` South: 1,169 delivered orders, 551,965.24
- West and Central rows in view: absent

## Views

- `vw_customer_analyst`: 630 rows
- `vw_region_revenue`: 2 rows, East and South only

## Tags

- Table tags: pii true, domain customer, retention synthetic-lab
- Email column tag: pii email
- Phone column tag: pii phone

## Policy branch simulation

Recorded with CASE expressions in the SQL, because a true admin view
cannot be shown in a single-user workspace:

- Admin branch email: real value. Non-admin branch: `***@example.com`
- Admin branch West standard customer: visible. Non-admin: hidden
- Non-admin East restricted customer: hidden

## Not run

- True admin view with a separate admin principal
- Group grants applied to real analyst groups
- Multi-user access test with separate principals

is_account_group_member('admins') returned false in this workspace, because Free Edition has no account-level admins group, so the run shows the restricted view only. The privileged branch wasn't exercised.

Forced-branch check, recorded Dec 21, 2026: CASE WHEN true returned customer1@example.com and 555-0101. CASE WHEN false returned ***@example.com and ***-***-01. This tests mask logic only, it does not prove a real admin session.
