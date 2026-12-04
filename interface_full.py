import tkinter as tk
from decimal import Decimal, InvalidOperation
from tkinter import messagebox, ttk


class PaymentApp:
    def __init__(self, root):
        self.cards = [
            {"bank": "Сбербанк", "number": "3456", "balance": Decimal("15000")},
            {"bank": "Тинькофф", "number": "7654", "balance": Decimal("2500.50")},
        ]
        root.title("Перевод между картами")
        root.resizable(False, False)
        form = ttk.Frame(root, padding=16)
        form.pack()

        ttk.Label(form, text="С карты").pack(anchor="w")
        self.source = ttk.Combobox(form, state="readonly", width=39)
        self.source.pack(fill="x", pady=(2, 10))

        ttk.Label(form, text="На карту").pack(anchor="w")
        self.recipient = ttk.Combobox(form, state="readonly", width=39)
        self.recipient.pack(fill="x", pady=(2, 10))

        ttk.Label(form, text="Сумма в рублях").pack(anchor="w")
        self.amount = ttk.Entry(form)
        self.amount.pack(fill="x", pady=(2, 10))

        button = ttk.Button(form, text="Перевести", command=self.transfer)
        button.pack(fill="x")
        self.status = ttk.Label(form)
        self.status.pack(anchor="w", pady=(8, 0))

        self.show_balances(0, 1)

    def show_balances(self, source, recipient):
        names = [
            f"{index}. {card['bank']} • {card['number'][-4:]} ({card['balance']:.2f} ₽)"
            for index, card in enumerate(self.cards, start=1)
        ]
        self.source["values"] = names
        self.recipient["values"] = names
        self.source.current(source)
        self.recipient.current(recipient)

    def transfer(self):
        source = self.source.current()
        recipient = self.recipient.current()
        if source < 0 or recipient < 0 or source == recipient:
            messagebox.showerror("Ошибка перевода", "Выберите две разные карты.")
            return

        try:
            amount = Decimal(self.amount.get().strip().replace(",", "."))
            if not amount.is_finite() or amount <= 0 or round(amount, 2) != amount:
                raise ValueError
        except (InvalidOperation, ValueError):
            messagebox.showerror("Ошибка перевода", "Введите сумму больше нуля с точностью до копейки.")
            return

        balance = self.cards[source]["balance"]
        if amount > balance:
            messagebox.showerror("Ошибка перевода", "Недостаточно средств.")
            return

        self.cards[source]["balance"] -= amount
        self.cards[recipient]["balance"] += amount
        self.show_balances(source, recipient)
        self.amount.delete(0, tk.END)
        self.status.config(text="Перевод выполнен.")


if __name__ == "__main__":
    root = tk.Tk()
    PaymentApp(root)
    root.mainloop()
