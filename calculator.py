import tkinter as tk
from tkinter import ttk


class Calculator:
    def __init__(self, root):
        self.root = root
        self.root.title("Калькулятор")
        self.root.resizable(False, False)

        self.display = tk.StringVar(value="0")
        self.stored_value = None
        self.pending_operator = None
        self.start_new_number = True

        self._build_ui()
        self.root.bind("<Key>", self._on_key)

    def _build_ui(self):
        frame = ttk.Frame(self.root, padding=12)
        frame.grid(row=0, column=0)

        screen = ttk.Entry(
            frame,
            textvariable=self.display,
            justify="right",
            font=("TkDefaultFont", 24),
            width=14,
            state="readonly",
        )
        screen.grid(row=0, column=0, columnspan=4, sticky="nsew", pady=(0, 10), ipady=8)

        buttons = [
            ("C", 1, 0, self.clear), ("⌫", 1, 1, self.backspace),
            ("÷", 1, 2, lambda: self.set_operator("/")),
            ("×", 1, 3, lambda: self.set_operator("*")),
            ("7", 2, 0, lambda: self.append_digit("7")),
            ("8", 2, 1, lambda: self.append_digit("8")),
            ("9", 2, 2, lambda: self.append_digit("9")),
            ("−", 2, 3, lambda: self.set_operator("-")),
            ("4", 3, 0, lambda: self.append_digit("4")),
            ("5", 3, 1, lambda: self.append_digit("5")),
            ("6", 3, 2, lambda: self.append_digit("6")),
            ("+", 3, 3, lambda: self.set_operator("+")),
            ("1", 4, 0, lambda: self.append_digit("1")),
            ("2", 4, 1, lambda: self.append_digit("2")),
            ("3", 4, 2, lambda: self.append_digit("3")),
            ("±", 4, 3, self.toggle_sign),
            ("0", 5, 0, lambda: self.append_digit("0")),
            (".", 5, 1, self.append_decimal),
            ("=", 5, 2, self.equals),
        ]

        for label, row, column, command in buttons:
            ttk.Button(frame, text=label, command=command).grid(
                row=row, column=column, sticky="nsew", padx=3, pady=3, ipadx=8, ipady=8
            )

        frame.grid_columnconfigure((0, 1, 2, 3), weight=1, uniform="buttons")

    def append_digit(self, digit):
        current = self.display.get()
        if self.start_new_number or current == "Ошибка":
            self.display.set(digit)
            self.start_new_number = False
        elif current == "0":
            self.display.set(digit)
        else:
            self.display.set(current + digit)

    def append_decimal(self):
        current = self.display.get()
        if self.start_new_number or current == "Ошибка":
            self.display.set("0.")
            self.start_new_number = False
        elif "." not in current:
            self.display.set(current + ".")

    def set_operator(self, operator):
        if self.display.get() == "Ошибка":
            self.clear()
        current = float(self.display.get())
        if self.pending_operator and not self.start_new_number:
            if not self._calculate(current):
                return
            current = float(self.display.get())
        self.stored_value = current
        self.pending_operator = operator
        self.start_new_number = True

    def equals(self):
        if self.pending_operator is None or self.stored_value is None:
            return
        self._calculate(float(self.display.get()))
        self.pending_operator = None
        self.stored_value = None
        self.start_new_number = True

    def _calculate(self, right):
        left = self.stored_value
        try:
            if self.pending_operator == "+":
                result = left + right
            elif self.pending_operator == "-":
                result = left - right
            elif self.pending_operator == "*":
                result = left * right
            elif self.pending_operator == "/":
                if right == 0:
                    raise ZeroDivisionError
                result = left / right
            else:
                return False
        except ZeroDivisionError:
            self.display.set("Ошибка")
            self.pending_operator = None
            self.stored_value = None
            self.start_new_number = True
            return False

        self.display.set(self._format_result(result))
        self.stored_value = result
        return True

    @staticmethod
    def _format_result(value):
        if value == 0:
            return "0"
        if value.is_integer():
            return str(int(value))
        return format(value, ".12g")

    def toggle_sign(self):
        current = self.display.get()
        if current == "Ошибка" or current == "0":
            return
        self.display.set(current[1:] if current.startswith("-") else "-" + current)
        self.start_new_number = False

    def backspace(self):
        current = self.display.get()
        if current == "Ошибка" or self.start_new_number:
            self.display.set("0")
            self.start_new_number = True
        else:
            shortened = current[:-1]
            self.display.set(shortened if shortened and shortened != "-" else "0")

    def clear(self):
        self.display.set("0")
        self.stored_value = None
        self.pending_operator = None
        self.start_new_number = True

    def _on_key(self, event):
        key = event.char
        if key.isdigit():
            self.append_digit(key)
        elif key == "." or key == ",":
            self.append_decimal()
        elif key in "+-*/":
            self.set_operator(key)
        elif key in "=\r":
            self.equals()
        elif event.keysym == "BackSpace":
            self.backspace()
        elif event.keysym == "Escape":
            self.clear()


def main():
    root = tk.Tk()
    Calculator(root)
    root.mainloop()


if __name__ == "__main__":
    main()
