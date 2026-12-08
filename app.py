from decimal import Decimal
from math import ceil, floor


def break_even(price: Decimal, cost: Decimal, fixed: Decimal):
    margin = price - cost
    if fixed == 0:
        return 0
    if margin <= 0:
        return None
    return ceil(fixed / margin)


def profit(cups: int, margin: Decimal, fixed: Decimal, k: Decimal = Decimal(0)):
    return cups * margin - fixed - k * cups ** 2


def sales_range(margin: Decimal, fixed: Decimal, k: Decimal) -> tuple[int, int]:
    discriminant = margin ** 2 - 4 * k * fixed
    if discriminant < 0:
        return None
    # это мы считаем 2 корня когда = 0. потом смотрим если между ними Pr>0 , или нет (тогда выводим none)
    root = discriminant.sqrt()
    first = max(0, ceil((margin - root) / (2 * k)))
    last = floor((margin + root) / (2 * k))
    if first <= last:
        return first, last
    return None


def monopoly(x: Decimal, y: Decimal, cost: Decimal) -> int:
    #те прибыль максимальна в вершине параболы
    cups = (x - y * cost) / 2
    return max(0, round(cups))  


def competition(x: Decimal, y: Decimal, cost: Decimal):
    # При ск p = mc
    return max(Decimal(0), x - y * cost)


def cournot(x: Decimal, y: Decimal, cost: Decimal, firms: int):
    # выпуск одной фирмы в курно
    return competition(x, y, cost) / (firms + 1)


''' СЛЕДУЮЩАЯ СТРОКА СДЕЛАЛА ИИ , Я ЕГО ПОПРОСИЛ, Я ЗАБЫЛ ЧТО ЭТО ТАКОЕ '''
if __name__ == "__main__":
    from interface_ai import main
    main()



