"""Local policy logic tests. These mirror the SQL policy rules and the
uneven synthetic data generation in Python. They do not replace the
Databricks rerun, they guard the logic in CI.
"""
from decimal import Decimal

ALLOWED_REGIONS = {"East", "South"}


def customer_filter(region, sensitivity, is_admin=False):
    return is_admin or (region in ALLOWED_REGIONS and sensitivity == "standard")


def orders_filter(region, is_admin=False):
    return is_admin or region in ALLOWED_REGIONS


def mask_email(email, is_admin=False):
    return email if is_admin else "***@" + email.split("@", 1)[1]


def mask_phone(phone, is_admin=False):
    return phone if is_admin else "***-***-" + phone[-2:]


def make_customers():
    customers = []
    for cid in range(1, 1001):
        region = ("East" if cid <= 400 else "South" if cid <= 700
                  else "West" if cid <= 900 else "Central")
        customers.append({
            "customer_id": cid,
            "region": region,
            "sensitivity": "restricted" if cid % 10 == 0 else "standard",
        })
    return customers


def make_orders():
    orders = []
    for oid in range(1, 5001):
        r = oid % 10
        region = "East" if r < 4 else "South" if r < 7 else "West" if r < 9 else "Central"
        amount = Decimal("23.50") + Decimal((oid * 7919) % 90000) / 100
        status = ("refunded" if oid % 7 == 0
                  else "cancelled" if oid % 11 == 0 else "delivered")
        orders.append({"order_id": oid, "region": region,
                       "amount": amount, "order_status": status})
    return orders


def test_customer_filter_depends_on_who_asks():
    assert customer_filter("East", "standard")
    assert customer_filter("South", "standard")
    assert not customer_filter("West", "standard")
    assert not customer_filter("Central", "standard")
    assert not customer_filter("East", "restricted")
    assert customer_filter("West", "restricted", is_admin=True)
    assert customer_filter("Central", "restricted", is_admin=True)


def test_visible_customers_match_databricks_rerun():
    customers = make_customers()
    assert len(customers) == 1000
    for region, total in [("East", 400), ("South", 300), ("West", 200), ("Central", 100)]:
        assert sum(1 for c in customers if c["region"] == region) == total
    visible = [c for c in customers if customer_filter(c["region"], c["sensitivity"])]
    assert len(visible) == 630
    assert sum(1 for c in visible if c["region"] == "East") == 360
    assert sum(1 for c in visible if c["region"] == "South") == 270
    assert sum(1 for c in visible if c["sensitivity"] == "standard") == 630
    assert sum(1 for c in visible if c["sensitivity"] == "restricted") == 0
    admin_visible = [c for c in customers
                     if customer_filter(c["region"], c["sensitivity"], is_admin=True)]
    assert len(admin_visible) == 1000


def test_masks_depend_on_who_asks():
    assert mask_email("customer1@example.com") == "***@example.com"
    assert mask_phone("555-0101") == "***-***-01"
    assert mask_email("customer1@example.com", is_admin=True) == "customer1@example.com"
    assert mask_phone("555-0101", is_admin=True) == "555-0101"


def test_orders_filter_and_revenue_view_do_not_leak():
    orders = make_orders()
    assert len(orders) == 5000
    assert len({o["amount"] for o in orders}) > 1000  # varied amounts
    visible = [o for o in orders if orders_filter(o["region"])]
    assert len(visible) == 3500
    revenue = {}
    for o in visible:
        if o["order_status"] == "delivered":
            count, total = revenue.get(o["region"], (0, Decimal("0")))
            revenue[o["region"]] = (count + 1, total + o["amount"])
    assert set(revenue) == {"East", "South"}  # no West/Central leak
    assert revenue["East"] == (1557, Decimal("738645.86"))
    assert revenue["South"] == (1169, Decimal("551965.24"))
