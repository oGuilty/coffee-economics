"""Окно подбора цены. Экономический расчёт находится в pricing.py."""
import tkinter as tk
from decimal import Decimal, InvalidOperation
from tkinter import ttk

from pricing import price_options


def add_pricing_tab(tabs: ttk.Notebook):
    panel = ttk.Frame(tabs, padding=14)
    tabs.add(panel, text="Подобрать цену")
    ttk.Label(panel, text="Какую цену поставить на кофе?", font=("Segoe UI", 17, "bold")).pack(anchor="w")
    ttk.Label(panel, text="Сравните два месяца с похожими условиями, когда кофе хватало всем.").pack(anchor="w")
    form = ttk.Frame(panel)
    form.pack(anchor="w", pady=10)
    fields = []
    captions = [
        ("Цена в первом месяце, ₽", "180"), ("Продано чашек", "480"),
        ("Цена во втором месяце, ₽", "220"), ("Продано чашек", "320"),
        ("Затраты на чашку, ₽", "100"), ("Расходы за месяц, ₽", "20000"),
        ("Максимум чашек за месяц", "600"), ("Искать цену от, ₽", "100"),
        ("Искать цену до, ₽", "300"),
    ]
    for i, (caption, default) in enumerate(captions):
        row, col = divmod(i, 2)
        ttk.Label(form, text=caption).grid(row=row, column=2*col, sticky="w")
        field = ttk.Entry(form, width=9)
        field.insert(0, default)
        field.grid(row=row, column=2*col+1, padx=(4, 12), pady=3)
        fields.append(field)
    result = ttk.Label(panel, font=("Segoe UI", 12, "bold"), wraplength=580)
    table = ttk.Treeview(panel, columns=("price", "sales", "profit"), show="headings", height=5)
    for key, title in zip(table["columns"], ["Цена, ₽", "Продажи, чашек", "Прибыль за месяц, ₽"]):
        table.heading(key, text=title)
        table.column(key, width=175, anchor="center")

    def calculate() -> None:
        table.delete(*table.get_children())
        try:
            values = [Decimal(field.get().strip().replace(",", ".")) for field in fields]
            if any(not v.is_finite() or abs(v) > 100_000_000 for v in values):
                raise ValueError("Введите конечные числа до 100 миллионов.")
            for i in (0, 1, 2, 3, 6, 7, 8):
                if values[i] != int(values[i]):
                    raise ValueError("Цены поиска, цены наблюдений и число чашек должны быть целыми.")
                values[i] = int(values[i])
            options = price_options(*values)
        except (ValueError, InvalidOperation) as error:
            result.config(text=str(error) if isinstance(error, ValueError) else "Проверьте числа в полях.")
            return
        ranked = sorted(options, key=lambda row: row[2], reverse=True)
        price, cups, income = ranked[0]
        result.config(text=f"Лучшая цена в диапазоне: {price} ₽. Продажи: {cups}. Прибыль: {income:,.2f} ₽".replace(",", " "))
        for row in ranked[:5]:
            table.insert("", "end", values=(row[0], row[1], f"{row[2]:,.2f}".replace(",", " ")))

    ttk.Button(panel, text="Сравнить цены", command=calculate).pack(anchor="w")
    result.pack(anchor="w", pady=8)
    ttk.Label(panel, text="Пять лучших вариантов по прибыли").pack(anchor="w")
    table.pack(anchor="w")
    calculate()
    return calculate
