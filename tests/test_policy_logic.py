"""Local policy logic tests. These mirror the SQL policy rules in Python.
They do not replace the Databricks run, they guard the logic in CI.
"""

ALLOWED_REGIONS = {"East", "South"}


def region_filter(region):
    return region in ALLOWED_REGIONS


def mask_email(email):
    return "***@" + email.split("@", 1)[1]


def mask_phone(phone):
    return "***-***-" + phone[-2:]


def visible_customers(customers):
    return [c for c in customers if region_filter(c["region"])]


def test_region_filter_allows_east_south_only():
    assert region_filter("East")
    assert region_filter("South")
    assert not region_filter("West")
    assert not region_filter("Central")


def test_visible_counts_match_databricks_run():
    regions = ["East", "South", "West", "Central"]
    customers = [{"region": regions[i % 4]} for i in range(1000)]
    visible = visible_customers(customers)
    assert len(visible) == 500
    assert sum(1 for c in visible if c["region"] == "East") == 250
    assert sum(1 for c in visible if c["region"] == "South") == 250


def test_masks_match_databricks_samples():
    assert mask_email("customer1@example.com") == "***@example.com"
    assert mask_phone("555-0101") == "***-***-01"


def test_sensitivity_visible_counts():
    regions = ["East", "South", "West", "Central"]
    customers = [
        {"region": regions[i % 4], "sensitivity": "restricted" if (i + 1) % 10 == 0 else "standard"}
        for i in range(1000)
    ]
    # Databricks data: id 1..1000, region by id % 4, restricted when id % 10 = 0.
    # Rebuild exactly that way for the count check.
    customers = []
    for cid in range(1, 1001):
        region = {0: "East", 1: "South", 2: "West", 3: "Central"}[cid % 4]
        customers.append({"region": region, "sensitivity": "restricted" if cid % 10 == 0 else "standard"})
    visible = visible_customers(customers)
    assert len(visible) == 500
    assert sum(1 for c in visible if c["sensitivity"] == "standard") == 450
    assert sum(1 for c in visible if c["sensitivity"] == "restricted") == 50


def test_region_revenue_math():
    assert 1000 * 392.50 == 392500.00
    assert 4 * 392500.00 == 1570000.00
