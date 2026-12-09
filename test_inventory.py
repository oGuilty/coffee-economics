from inventory import best_order, day_profit


def test_unsold_croissants_are_paid_for():
    assert day_profit(order=12, demand=8, cost=80, price=180) == 480


def test_sales_cannot_exceed_stock():
    assert day_profit(order=12, demand=16, cost=80, price=180) == 1200


def test_best_order_for_five_days():
    assert best_order([8, 10, 12, 14, 16], cost=80, price=180) == (12, 984)


def test_zero_order_when_sales_lose_money():
    assert best_order([8, 10], cost=100, price=80) == (0, 0)
