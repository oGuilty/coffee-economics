from app import break_even


def test_break_even_rounds_up():
    assert break_even(price=250, cost=100, fixed=1000) == 7

def test_break_even_without_margin():
    assert break_even(price=100, cost=100, fixed=1000) is None
