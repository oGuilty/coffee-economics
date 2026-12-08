"""Подбор цены по продажам за два сопоставимых месяца."""
from decimal import Decimal

from app import profit


def price_options(price1: int, sales1: int, price2: int, sales2: int,
                  cost: Decimal, fixed: Decimal, capacity: int,
                  low: int, high: int) -> list[tuple[int, int, Decimal]]:
    if min(price1, price2, sales1, sales2, cost, fixed, capacity, low) < 0:
        raise ValueError("Цены, продажи и расходы должны быть неотрицательными.")
    if price1 > price2:
        price1, price2 = price2, price1
        sales1, sales2 = sales2, sales1
    if price1 == price2 or sales1 <= sales2:
        raise ValueError("Нужны две разные цены и меньше продаж при более высокой цене.")
    if high < low or high - low > 10000:
        raise ValueError("Проверьте границы поиска: диапазон должен быть от 0 до 10 000 ₽ шириной.")

    options = []
    for price in range(low, high + 1):
        # Прямая через две точки. Округляем спрос вниз до целых чашек.
        demand = sales1 + (price - price1) * (sales2 - sales1) // (price2 - price1)
        cups = min(capacity, max(0, demand))
        income = profit(cups, price - cost, fixed)
        options.append((price, cups, income))
    return options
