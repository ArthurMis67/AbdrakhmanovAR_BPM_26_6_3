import json
import sqlite3
import tkinter as tk
from contextlib import closing
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path
from tkinter import messagebox, ttk


MAX_BALANCE = 2 ** 63 - 1


def to_kopecks(value, *, round_legacy=False):
    try:
        amount = Decimal(str(value).replace(",", "."))
        if not amount.is_finite() or amount < 0 or amount > Decimal(MAX_BALANCE) / 100:
            raise ValueError("Недопустимая сумма.")
        rounded = amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        if not round_legacy and rounded != amount:
            raise ValueError("Введите сумму с точностью до копейки.")
    except InvalidOperation as error:
        raise ValueError("Недопустимая сумма.") from error
    return int(rounded * 100)


class CardDatabase:
    def __init__(self, path, legacy_path):
        self.path = path
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            initialized = db.execute(
                "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'cards'"
            ).fetchone()
            if initialized:
                return

            db.execute("""
                CREATE TABLE cards (
                    id TEXT PRIMARY KEY NOT NULL,
                    bank TEXT NOT NULL,
                    number TEXT NOT NULL,
                    balance_kopecks INTEGER NOT NULL
                        CHECK (typeof(balance_kopecks) = 'integer' AND balance_kopecks >= 0)
                )
            """)
            cards = [
                {"id": "demo-1", "bank": "Сбербанк", "number": "3456", "balance": 15000},
                {"id": "demo-2", "bank": "Тинькофф", "number": "7654", "balance": "2500.50"},
            ]
            if legacy_path.exists():
                with legacy_path.open(encoding="utf-8-sig") as file:
                    cards = json.load(file)
                if not isinstance(cards, list):
                    raise ValueError("В cards.json ожидался список карт.")
            for card in cards:
                db.execute(
                    "INSERT INTO cards (id, bank, number, balance_kopecks) VALUES (?, ?, ?, ?)",
                    (card["id"], card["bank"], card["number"],
                     to_kopecks(card["balance"], round_legacy=True)),
                )

    def load_cards(self):
        with closing(sqlite3.connect(self.path)) as db:
            db.row_factory = sqlite3.Row
            cards = [dict(row) for row in db.execute(
                "SELECT id, bank, number, balance_kopecks FROM cards ORDER BY rowid"
            )]
        for card in cards:
            card["balance"] = Decimal(card.pop("balance_kopecks")) / 100
        return cards

    def transfer(self, source_id, recipient_id, amount):
        kopecks = to_kopecks(amount)
        if kopecks == 0:
            raise ValueError("Сумма перевода должна быть больше нуля.")
        if source_id == recipient_id:
            raise ValueError("Нельзя перевести на ту же карту.")

        with closing(sqlite3.connect(self.path)) as db, db:
            debit = db.execute("""
                UPDATE cards SET balance_kopecks = balance_kopecks - ?
                WHERE id = ? AND balance_kopecks >= ?
            """, (kopecks, source_id, kopecks))
            if debit.rowcount != 1:
                raise ValueError("Карта списания недоступна или на ней недостаточно средств.")
            credit = db.execute("""
                UPDATE cards SET balance_kopecks = balance_kopecks + ?
                WHERE id = ? AND balance_kopecks <= ?
            """, (kopecks, recipient_id, MAX_BALANCE - kopecks))
            if credit.rowcount != 1:
                raise ValueError("Карта получателя недоступна или превышен лимит баланса.")


class PaymentApp:
    def __init__(self, root, database):
        self.database = database
        root.title("Перевод между картами")
        root.resizable(False, False)

        form = ttk.Frame(root, padding=16)
        form.pack(fill="both", expand=True)

        ttk.Label(form, text="С карты").pack(anchor="w")
        self.source = ttk.Combobox(form, state="readonly", width=39)
        self.source.pack(fill="x", pady=(2, 10))

        ttk.Label(form, text="На карту").pack(anchor="w")
        self.recipient = ttk.Combobox(form, state="readonly", width=39)
        self.recipient.pack(fill="x", pady=(2, 10))

        ttk.Label(form, text="Сумма в рублях").pack(anchor="w")
        self.amount = ttk.Entry(form)
        self.amount.pack(fill="x", pady=(2, 10))

        self.pay_button = ttk.Button(form, text="Перевести", command=self.transfer)
        self.pay_button.pack(fill="x")
        self.status = ttk.Label(form)
        self.status.pack(anchor="w", pady=(8, 0))

        self.reload_cards()
        if len(self.cards) >= 2:
            self.source.current(0)
            self.recipient.current(1)

    def reload_cards(self):
        self.cards = self.database.load_cards()
        names = [
            f"{index}. {card['bank']} • {card['number'][-4:]} ({card['balance']:.2f} ₽)"
            for index, card in enumerate(self.cards, start=1)
        ]
        self.source["values"] = names
        self.recipient["values"] = names
        if len(names) < 2:
            self.pay_button.state(["disabled"])
            self.status.config(text="Для перевода нужны две карты.")

    def transfer(self):
        source_index = self.source.current()
        recipient_index = self.recipient.current()
        if source_index < 0 or recipient_index < 0:
            messagebox.showerror("Ошибка перевода", "Выберите обе карты.")
            return

        try:
            self.database.transfer(
                self.cards[source_index]["id"],
                self.cards[recipient_index]["id"],
                self.amount.get().strip(),
            )
        except (ValueError, sqlite3.Error) as error:
            messagebox.showerror("Ошибка перевода", str(error))
            return

        self.reload_cards()
        self.source.current(source_index)
        self.recipient.current(recipient_index)
        self.amount.delete(0, tk.END)
        self.status.config(text="Перевод выполнен.")


if __name__ == "__main__":
    root = tk.Tk()
    try:
        folder = Path(__file__).resolve().parent
        database = CardDatabase(folder / "cards.sqlite3", folder / "cards.json")
        PaymentApp(root, database)
    except (sqlite3.Error, OSError, ValueError, TypeError, KeyError) as error:
        root.withdraw()
        messagebox.showerror("Ошибка загрузки карт", str(error))
        root.destroy()
    else:
        root.mainloop()
