"""Вкладка заказа круассанов."""
from tkinter import ttk
from decimal import Decimal, InvalidOperation

from inventory import best_order, day_profit


def add_inventory_tab(tabs: ttk.Notebook):
    panel = ttk.Frame(tabs, padding=14)
    tabs.add(panel, text="Круассаны")
    ttk.Label(panel, text="Сколько круассанов заказать на завтра?",
              font=("Segoe UI", 17, "bold")).pack(anchor="w")
    ttk.Label(panel, text="Запас покупают утром. Вечером непроданные круассаны списывают.").pack(anchor="w")
    fields = []
    for caption, default in [
        ("Спрос за похожие дни, штук через пробел", "8 10 12 14 16"),
        ("Закупка одного круассана, ₽", "80"),
        ("Цена продажи, ₽", "180"),
    ]:
        ttk.Label(panel, text=caption).pack(anchor="w", pady=(8, 0))
        entry = ttk.Entry(panel, width=40)
        entry.insert(0, default)
        entry.pack(anchor="w")
        fields.append(entry)

    answer = ttk.Label(panel, font=("Segoe UI", 12, "bold"), wraplength=560)
    table = ttk.Treeview(panel, columns=("demand", "sold", "left", "profit"), show="headings", height=5)
    for key, title in zip(table["columns"], ("Спрос", "Продано", "Списано", "Прибыль, ₽")):
        table.heading(key, text=title)
        table.column(key, width=115, anchor="center")

    def calculate() -> None:
        table.delete(*table.get_children())
        try:
            items = fields[0].get().replace(",", " ").split()
            if len(items) > 366:
                raise ValueError("Введите спрос максимум за 366 дней.")
            history = [int(item) for item in items]
            cost, price = [Decimal(field.get().strip().replace(",", ".")) for field in fields[1:]]
            if any(not v.is_finite() or not 0 <= v <= 100_000_000 or v.as_tuple().exponent < -2
                   for v in (cost, price)):
                raise ValueError("Введите цены от 0 до 100 млн ₽, до двух знаков после запятой.")
            if any(n > 100_000_000 for n in history):
                raise ValueError("Проверьте количество круассанов.")
            order, average = best_order(history, cost, price)
        except (ValueError, InvalidOperation) as error:
            message = str(error)
            answer.config(text=message if message and message[0].isalpha() and not message.isascii()
                          else "Проверьте ввод: спрос — целые числа, цены — суммы в рублях.")
            return
        answer.config(text=f"Заказать: {order} шт.   Средняя прибыль за день: {average:.2f} ₽")
        for demand in history:
            sold = min(order, demand)
            table.insert("", "end", values=(demand, sold, order - sold,
                                            f"{day_profit(order, demand, cost, price):.2f}"))

    ttk.Button(panel, text="Подобрать заказ", command=calculate).pack(anchor="w", pady=8)
    answer.pack(anchor="w")
    ttk.Label(panel, text="Как этот заказ сработал бы в каждый из введённых дней").pack(anchor="w", pady=(8, 0))
    table.pack(anchor="w")
    calculate()
    return calculate
