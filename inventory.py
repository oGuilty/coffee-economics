from decimal import Decimal


def day_profit(order: int, demand: int, cost: Decimal, price: Decimal) -> Decimal:
    sold = min(order, demand)
    return sold * price - order * cost


def best_order(history: list[int], cost: Decimal, price: Decimal) -> tuple[int, Decimal]:
    if not history or min(history) < 0:
        raise ValueError("Введите спрос хотя бы за один день. Количество должно быть от нуля.")
    if cost < 0 or price < 0:
        raise ValueError("Цена и закупочная стоимость должны быть от нуля.")

    best = 0
    best_total = Decimal(0)
    for order in sorted(set(history)):
        total = Decimal(0)
        for demand in history:
            total += day_profit(order, demand, cost, price)
        if total > best_total:
            best = order
            best_total = total
    return best, best_total / len(history)
