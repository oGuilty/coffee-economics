"""Интерфейс, созданный с помощью ИИ: окно, ввод и график."""
import tkinter as tk
from decimal import Decimal, InvalidOperation

from tkinter import ttk

from app import break_even, competition, cournot, monopoly, profit, sales_range


def read_amount(text: str) -> Decimal:
    amount = Decimal(text.strip().replace(",", "."))
    if (not amount.is_finite() or not 0 <= amount < 100_000_000
            or amount.as_tuple().exponent < -2):
        raise ValueError
    return amount


def chart(canvas: tk.Canvas, margin: Decimal, fixed: Decimal, k: Decimal, limit: int, marks: list[int]) -> None:
    canvas.delete("all")
    width = int(canvas["width"])
    left, right, top, bottom = 110, width - 28, 23, 153
    volumes = sorted({limit * step // 160 for step in range(161)} | set(marks))
    values = [profit(q, margin, fixed, k) for q in volumes]
    low, high = min(0, min(values)), max(0, max(values))
    if high == low:
        low, high = -100, 100

    def y(value: Decimal) -> float:
        return bottom - float((value - low) / (high - low)) * (bottom - top)

    for value in sorted({low, 0, high}):
        canvas.create_line(left, y(value), right, y(value), fill="#cfc9bc")
        canvas.create_text(left - 6, y(value), text=f"{value:,.2f}".replace(",", " "),
                           anchor="e", font=("Segoe UI", 9))
    points = []
    for q, value in zip(volumes, values):
        points.extend([left + q / limit * (right - left), y(value)])
    canvas.create_line(*points, fill="#287054", width=3)
    for x, label in [(left, "0"), (right, str(limit))]:
        canvas.create_text(x, bottom + 17, text=label, anchor="w" if x == left else "e")
    for threshold in marks:
        x = left + threshold / limit * (right - left)
        point = y(profit(threshold, margin, fixed, k))
        canvas.create_oval(x-5, point-5, x+5, point+5, fill="#bd582d", outline="")


def main() -> None:
    window = tk.Tk()
    window.title("Кофейня · Калькулятор")
    cream = "#f6f2e8"
    window.configure(bg=cream, padx=26, pady=18)

    def label(parent: tk.Widget, text: str, size: int, bold: bool = False) -> tk.Label:
        return tk.Label(parent, text=text, bg=cream, fg="#233e32",
                        font=("Segoe UI", size, "bold" if bold else "normal"))

    tabs = ttk.Notebook(window)
    tabs.pack()
    basic = tk.Frame(tabs, bg=cream, padx=10, pady=10)
    model = tk.Frame(tabs, bg=cream, padx=10, pady=10)
    tabs.add(basic, text="Безубыточность")
    tabs.add(model, text="Монополист")

    label(basic, "ЭКОНОМИКА КОФЕЙНИ", 10, True).pack(anchor="w")
    label(basic, "Сколько чашек нужно продать?", 24, True).pack(anchor="w")
    form = tk.Frame(basic, bg=cream)
    form.pack(anchor="w", pady=12)
    entries = []
    for column, (name, default) in enumerate([
        ("Цена чашки, ₽", "250"), ("Базовые затраты c, ₽", "100"),
        ("Расходы за месяц¹, ₽", "90000")
    ]):
        label(form, name, 10).grid(row=0, column=column, sticky="w")
        entry = tk.Entry(form, width=17, font=("Segoe UI", 13))
        entry.insert(0, default)
        entry.grid(row=1, column=column, padx=(0, 12))
        entries.append(entry)
    label(basic, "¹ Постоянные расходы, например аренда и оклады.", 10).pack(anchor="w")
    formula = tk.Frame(basic, bg=cream)
    formula.pack(anchor="w", pady=(6, 0))
    label(formula, "Переменные издержки = c × Q + k × Q²      k =", 10).pack(side="left")
    growth = tk.Entry(formula, width=8, font=("Segoe UI", 11))
    growth.insert(0, "0")
    growth.pack(side="left")
    label(basic, "Q — число чашек. Попробуйте k = 0,05 для роста затрат при большой нагрузке.", 10).pack(anchor="w")
    result = label(basic, "", 17, True)
    detail = label(basic, "", 10)
    canvas = tk.Canvas(basic, width=620, height=190, bg="#fffdf7", highlightthickness=0)

    def calculate() -> None:
        try:
            price, cost, fixed = [read_amount(entry.get()) for entry in entries]
            k = read_amount(growth.get())
        except (ValueError, InvalidOperation):
            result.config(text="Проверьте введённые суммы")
            detail.config(text="Введите сумму от 0 до 99 999 999,99 ₽ с точностью до двух знаков.")
            canvas.delete("all")
            return
        margin = price - cost
        marks = []
        if k > 0:
            bounds = sales_range(margin, fixed, k)
            limit = max(10, round(max(0, margin) / k * Decimal("1.1")))
            message = "Покрыть расходы невозможно"
            if bounds is not None:
                first, last = bounds
                marks = sorted(set(bounds))
                message = f"Без убытка: от {first} до {last} чашек"
                if first == last:
                    message = f"Без убытка только при выпуске {first} чашек"
            note = f"Переменные издержки за месяц: {cost} × Q + {k} × Q² ₽."
        else:
            threshold = break_even(price, cost, fixed)
            limit = max(10, threshold * 2) if threshold is not None else 1000
            message = "Покрыть расходы невозможно"
            if threshold is not None:
                marks = [threshold]
                message = f"Минимум чашек за месяц: {threshold:,}".replace(",", " ")
            note = f"После затрат на одну чашку остаётся {margin:.2f} ₽."
        result.config(text=message)
        detail.config(text=note)
        chart(canvas, margin, fixed, k, limit, marks)

    tk.Button(basic, text="Рассчитать", command=calculate, bg="#24583f", fg="white",
              font=("Segoe UI", 11, "bold"), padx=18, pady=4).pack(anchor="w", pady=10)
    result.pack(anchor="w")
    detail.pack(anchor="w")
    label(basic, "Прибыль за месяц, ₽", 11, True).pack(anchor="w", pady=(14, 4))
    canvas.pack()
    label(basic, "Продано чашек за месяц →", 10).pack(anchor="e")
    actions = [calculate]

    def market_tab(panel: tk.Frame, mode: str) -> None:
        titles = {"Монополист": "Сколько чашек выгодно производить?",
                  "СК": "Совершенная конкуренция", "Олигополия": "Олигополия по Курно"}
        label(panel, titles[mode], 21, True).pack(anchor="w")
        label(panel, "Рыночный спрос за месяц: Q = x − y × P", 11).pack(anchor="w")
        inputs = [("x — спрос при нулевой цене, чашек", "1200"),
                  ("y — снижение спроса при росте цены на 1 ₽", "4"),
                  ("Затраты на одну чашку, ₽", "100")]
        if mode != "СК":
            inputs.append(("Постоянные расходы одной фирмы за месяц, ₽", "20000"))
        if mode == "Олигополия":
            inputs.append(("Число одинаковых фирм (минимум 2)", "3"))
        fields = []
        for caption, initial in inputs:
            label(panel, caption, 10).pack(anchor="w", pady=(5, 0))
            field = tk.Entry(panel, font=("Segoe UI", 12))
            field.insert(0, initial)
            field.pack(anchor="w")
            fields.append(field)
        answer = label(panel, "", 13, True)

        def solve() -> None:
            try:
                values = [read_amount(field.get()) for field in fields]
                x, y, cost = values[:3]
                if y == 0:
                    raise ValueError("Коэффициент y должен быть больше нуля.")
                if mode == "СК":
                    market = competition(x, y, cost)
                    price = cost
                    lines = [f"Весь рынок: {market:.2f} чашек в месяц"]
                elif mode == "Олигополия":
                    fixed, count = values[3:]
                    firms = int(count)
                    if firms != count or firms < 2:
                        raise ValueError("Введите целое число фирм от двух.")
                    cups = cournot(x, y, cost, firms)
                    market = cups * firms
                    price = (x - market) / y
                    total = profit(cups, price - cost, fixed)
                    lines = [f"Одна фирма: {cups:.2f} чашек в месяц",
                             f"Весь рынок: {market:.2f} чашек в месяц",
                             f"Прибыль одной фирмы: {total:.2f} ₽"]
                else:
                    market = monopoly(x, y, cost)
                    price = (x - market) / y
                    total = profit(market, price - cost, values[3])
                    lines = [f"Выпуск: {market} чашек в месяц", f"Прибыль: {total:.2f} ₽"]
                lines.append(f"Цена чашки: {price:.2f} ₽" if market else "Продаж нет")
                answer.config(text="\n".join(lines))
            except (ValueError, InvalidOperation) as error:
                message = str(error) if isinstance(error, ValueError) else ""
                answer.config(text=message or "Введите неотрицательные числа, до двух знаков после запятой.")

        tk.Button(panel, text="Рассчитать", command=solve, bg="#24583f", fg="white",
                  font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=10)
        answer.pack(anchor="w")
        actions.append(solve)
        solve()

    market_tab(model, "Монополист")
    for mode in ["СК", "Олигополия"]:
        panel = tk.Frame(tabs, bg=cream, padx=10, pady=10)
        tabs.add(panel, text=mode)
        market_tab(panel, mode)
    from pricing_ui import add_pricing_tab
    actions.append(add_pricing_tab(tabs))
    tabs.select(tabs.tabs()[-1])
    from inventory_ui import add_inventory_tab
    actions.append(add_inventory_tab(tabs))
    window.bind("<Return>", lambda event: actions[tabs.index("current")]())
    calculate()
    window.mainloop()


if __name__ == "__main__":
    main()






