import tkinter as tk
from tkinter import ttk, messagebox
import json
import urllib.request


API_URL = "https://open.er-api.com/v6/latest/"
CURRENCIES = ["USD", "EUR", "GBP", "JPY", "CNY", "RUB", "UAH", "KZT", "BYN", "CAD", "AUD", "CHF"]


class CurrencyConverter:
    def __init__(root):
        root.title("Конвертер валют")
        root.resizable(False, False)

        frame = ttk.Frame(root, padding=16)
        frame.grid()

        ttk.Label(frame, text="Сумма:").grid(row=0, column=0, sticky="w")
        root.amount = tk.StringVar(value="1")
        ttk.Entry(frame, textvariable=root.amount, width=20).grid(row=1, column=0, padx=(0, 8))

        ttk.Label(frame, text="Из:").grid(row=0, column=1, sticky="w")
        root.from_currency = tk.StringVar(value="USD")
        ttk.Combobox(frame, textvariable=root.from_currency, values=CURRENCIES, width=9, state="readonly").grid(row=1, column=1)

        ttk.Label(frame, text="В:").grid(row=0, column=2, sticky="w", padx=(8, 0))
        root.to_currency = tk.StringVar(value="EUR")
        ttk.Combobox(frame, textvariable=root.to_currency, values=CURRENCIES, width=9, state="readonly").grid(row=1, column=2, padx=(8, 0))

        ttk.Button(frame, text="Конвертировать", command=lambda: convert(root)).grid(row=2, column=0, columnspan=3, sticky="ew", pady=12)

        root.result = tk.StringVar(value="Введите сумму")
        ttk.Label(frame, textvariable=root.result, font=("TkDefaultFont", 16), anchor="center").grid(row=3, column=0, columnspan=3, sticky="ew", ipady=12)

        root.status = tk.StringVar(value="Курс загружается при конвертации")
        ttk.Label(frame, textvariable=root.status, foreground="#666666").grid(row=4, column=0, columnspan=3, sticky="w")


def fetch_rates(base):
    with urllib.request.urlopen(API_URL + base, timeout=10) as response:
        data = json.loads(response.read().decode("utf-8"))
    if data.get("result") != "success":
        raise RuntimeError("Сервис не смог получить курсы")
    return data["rates"], data.get("time_last_update_utc", "")


def convert(root):
    try:
        amount = float(root.amount.get().replace(" ", "").replace(",", "."))
        if amount < 0:
            raise ValueError

        base = root.from_currency.get()
        target = root.to_currency.get()
        rates, update_time = fetch_rates(base)

        if target not in rates:
            raise RuntimeError(f"Для валюты {target} нет курса")

        converted = amount * float(rates[target])
        root.result.set(f"{converted:,.2f} {target}".replace(",", " "))
        root.status.set(f"Курс обновлён: {update_time}" if update_time else "Курс обновлён")
    except (ValueError, TypeError):
        messagebox.showerror("Ошибка", "Введите корректную сумму")
    except Exception as exc:
        messagebox.showerror("Ошибка", f"Не удалось получить курс:\n{exc}")


def main():
    root = tk.Tk()
    CurrencyConverter(root)
    root.mainloop()


if __name__ == "__main__":
    main()
