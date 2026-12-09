from pricing import price_options


def test_capacity_limits_sales():
    options = price_options(180, 480, 220, 320, 100, 20000, 300, 200, 200)
    assert options == [(200, 300, 10000)]


def test_best_price_with_limited_capacity():
    options = price_options(180, 480, 220, 320, 100, 20000, 300, 100, 300)
    best = max(options, key=lambda row: row[2])
    assert best == (225, 300, 17500)
