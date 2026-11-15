import tkinter as tk
from tkinter import ttk, messagebox
import asyncio
import aiohttp
import threading
import re
import qrcode
from PIL import ImageTk, Image
import webbrowser


class PaymentApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Перевод средств")
        self.root.geometry("500x650")
        self.root.resizable(False, False)
        self.sbp_link = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"

        self.bg_color = "#1E1E2E"
        self.card_color = "#2A2A3C"
        self.text_color = "#FFFFFF"
        self.text_muted = "#A6A6B5"
        self.accent_color = "#4F46E5"
        self.accent_hover = "#4338CA"
        self.entry_bg = "#383850"

        self.root.configure(bg=self.bg_color)

        self.setup_styles()
        self.create_widgets()

    def setup_styles(self):
        style = ttk.Style()
        style.theme_use('clam')

        style.configure(".", background=self.bg_color, foreground=self.text_color, font=("Segoe UI", 10))

        style.configure("Card.TFrame", background=self.card_color, relief="flat")
        style.configure("TFrame", background=self.bg_color)

        style.configure("TLabel", background=self.bg_color, foreground=self.text_color)
        style.configure("Card.TLabel", background=self.card_color, foreground=self.text_color)
        style.configure("Muted.TLabel", background=self.bg_color, foreground=self.text_muted, font=("Segoe UI", 9))
        style.configure("CardMuted.TLabel", background=self.card_color, foreground=self.text_muted,
                        font=("Segoe UI", 9))

        style.configure("Header.TLabel", background=self.bg_color, foreground=self.text_color,
                        font=("Segoe UI", 18, "bold"))

        style.configure("TEntry", fieldbackground=self.entry_bg, foreground=self.text_color,
                        borderwidth=0, insertcolor=self.text_color, padding=8)
        style.map("TEntry", fieldbackground=[("focus", self.entry_bg)])

        style.configure("TCombobox", fieldbackground=self.entry_bg, background=self.entry_bg,
                        foreground=self.text_color, arrowcolor=self.text_color, padding=8)
        style.map("TCombobox", fieldbackground=[("readonly", self.entry_bg)],
                  selectbackground=[("readonly", self.entry_bg)])

        style.configure("TRadiobutton", background=self.bg_color, foreground=self.text_color, font=("Segoe UI", 10))
        style.map("TRadiobutton", background=[("active", self.bg_color)],
                  indicatorcolor=[("selected", self.accent_color)])

        style.configure("Accent.TButton", background=self.accent_color, foreground=self.text_color,
                        font=("Segoe UI", 11, "bold"), borderwidth=0, padding=12)
        style.map("Accent.TButton", background=[("active", self.accent_hover), ("disabled", "#555566")])

        style.configure("Secondary.TButton", background=self.entry_bg, foreground=self.text_color,
                        font=("Segoe UI", 10), borderwidth=0, padding=10)
        style.map("Secondary.TButton", background=[("active", "#4A4A60")])

    def create_widgets(self):
        main_frame = ttk.Frame(self.root, padding=30)
        main_frame.pack(fill="both", expand=True)
        main_frame.columnconfigure(0, weight=1)

        ttk.Label(main_frame, text="Перевод средств", style="Header.TLabel").grid(
            row=0, column=0, pady=(0, 20), sticky="w")

        method_frame = ttk.Frame(main_frame)
        method_frame.grid(row=1, column=0, pady=(0, 20), sticky="w")

        self.payment_method = tk.StringVar(value="card")
        ttk.Radiobutton(method_frame, text="Карта", variable=self.payment_method,
                        value="card", command=self.toggle_methods).pack(side="left", padx=(0, 20))
        ttk.Radiobutton(method_frame, text="СБП (QR)", variable=self.payment_method,
                        value="sbp", command=self.toggle_methods).pack(side="left")

        self.form_frame = ttk.Frame(main_frame, style="Card.TFrame", padding=20)
        self.form_frame.grid(row=2, column=0, sticky="ew")
        self.form_frame.columnconfigure(0, weight=1)

        self.card_frame = ttk.Frame(self.form_frame, style="Card.TFrame")
        self.card_frame.grid(row=0, column=0, sticky="ew")
        self.card_frame.columnconfigure(0, weight=1)

        ttk.Label(self.card_frame, text="Номер карты", style="CardMuted.TLabel").grid(row=0, column=0, sticky="w",
                                                                                      pady=(0, 2))
        self.card_var = tk.StringVar()
        self.card_entry = ttk.Entry(self.card_frame, textvariable=self.card_var, font=("Consolas", 12))
        self.card_entry.grid(row=1, column=0, sticky="ew", pady=(0, 12))
        self.card_entry.bind("<KeyRelease>", self.format_card_number)

        ttk.Label(self.card_frame, text="Срок действия (ММ/ГГ)", style="CardMuted.TLabel").grid(row=2, column=0,
                                                                                                sticky="w", pady=(0, 2))
        self.exp_var = tk.StringVar()
        self.exp_entry = ttk.Entry(self.card_frame, textvariable=self.exp_var, font=("Consolas", 12))
        self.exp_entry.grid(row=3, column=0, sticky="ew", pady=(0, 12))
        self.exp_entry.bind("<KeyRelease>", self.format_expiry)

        ttk.Label(self.card_frame, text="CVC/CVV", style="CardMuted.TLabel").grid(row=4, column=0, sticky="w",
                                                                                  pady=(0, 2))
        self.cvc_var = tk.StringVar()
        self.cvc_entry = ttk.Entry(self.card_frame, textvariable=self.cvc_var, show="*", font=("Consolas", 12))
        self.cvc_entry.grid(row=5, column=0, sticky="ew", pady=(0, 12))

        ttk.Label(self.card_frame, text="Имя держателя", style="CardMuted.TLabel").grid(row=6, column=0, sticky="w",
                                                                                        pady=(0, 2))
        self.name_var = tk.StringVar()
        self.name_entry = ttk.Entry(self.card_frame, textvariable=self.name_var)
        self.name_entry.grid(row=7, column=0, sticky="ew", pady=(0, 5))

        self.sbp_frame = ttk.Frame(self.form_frame, style="Card.TFrame")
        self.sbp_frame.grid(row=0, column=0, sticky="ew")
        self.sbp_frame.columnconfigure(0, weight=1)

        ttk.Label(self.sbp_frame, text="Оплата через СБП", style="Card.TLabel", font=("Segoe UI", 12, "bold")).grid(
            row=0, column=0, pady=15)
        ttk.Label(self.sbp_frame, text="Нажмите кнопку ниже, чтобы\nсгенерировать QR-код для перевода.",
                  style="CardMuted.TLabel", justify="center").grid(row=1, column=0, pady=5)

        self.btn_qr = ttk.Button(self.sbp_frame, text="Сгенерировать QR-код", style="Secondary.TButton",
                                 command=self.show_qr_window)
        self.btn_qr.grid(row=2, column=0, pady=20)

        self.sbp_frame.grid_remove()

        sum_frame = ttk.Frame(main_frame)
        sum_frame.grid(row=3, column=0, pady=(20, 15), sticky="ew")
        sum_frame.columnconfigure(0, weight=1)

        ttk.Label(sum_frame, text="Сумма перевода (₽)", style="Muted.TLabel").grid(row=0, column=0, sticky="w",
                                                                                   pady=(0, 8))

        input_row = ttk.Frame(sum_frame)
        input_row.grid(row=1, column=0, sticky="ew")
        input_row.columnconfigure(0, weight=1)

        self.amount_var = tk.StringVar()
        self.amount_entry = ttk.Entry(input_row, textvariable=self.amount_var, font=("Segoe UI", 14, "bold"))
        self.amount_entry.grid(row=0, column=0, sticky="ew", padx=(0, 10))

        self.quick_sums = ["500", "1000", "1500", "5000"]
        self.sum_combo = ttk.Combobox(input_row, values=self.quick_sums, width=10, state="readonly")
        self.sum_combo.grid(row=0, column=1)
        self.sum_combo.set("Быстро")
        self.sum_combo.bind("<<ComboboxSelected>>", self.set_quick_sum)

        self.pay_btn = ttk.Button(main_frame, text="Перевести", style="Accent.TButton", command=self.start_payment)
        self.pay_btn.grid(row=4, column=0, pady=(15, 20), sticky="ew")

        self.status_var = tk.StringVar(value="Введите данные для перевода")
        self.status_label = ttk.Label(main_frame, textvariable=self.status_var,
                                      font=("Segoe UI", 10), foreground=self.text_muted, wraplength=400,
                                      justify="center")
        self.status_label.grid(row=5, column=0, sticky="ew")

    def toggle_methods(self):
        if self.payment_method.get() == "card":
            self.sbp_frame.grid_remove()
            self.card_frame.grid()
            self.pay_btn.config(text="Перевести с карты")
            self.status_var.set("Введите данные карты")
        else:
            self.card_frame.grid_remove()
            self.sbp_frame.grid()
            self.pay_btn.config(text="Проверить оплату по СБП")
            self.status_var.set("Ожидание оплаты по QR-коду...")

    def set_quick_sum(self, event=None):
        selected = self.sum_combo.get()
        if selected:
            self.amount_var.set(selected)

    def format_card_number(self, event=None):
        digits = re.sub(r'\D', '', self.card_var.get())[:16]
        formatted = ' '.join([digits[i:i + 4] for i in range(0, len(digits), 4)])
        self.card_var.set(formatted)
        self.card_entry.icursor(tk.END)

    def format_expiry(self, event=None):
        digits = re.sub(r'\D', '', self.exp_var.get())[:4]
        if len(digits) >= 3:
            formatted = f"{digits[:2]}/{digits[2:]}"
        else:
            formatted = digits
        self.exp_var.set(formatted)
        self.exp_entry.icursor(tk.END)

    def show_qr_window(self):
        try:
            amount = float(self.amount_var.get().replace(",", "."))
            if amount <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Ошибка ввода", "Пожалуйста, введите корректную сумму больше нуля.")
            return

        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        qr.add_data(self.sbp_link)
        qr.make(fit=True)

        img = qr.make_image(fill_color="black", back_color="white")
        img = img.resize((250, 250), Image.Resampling.NEAREST)
        img_tk = ImageTk.PhotoImage(img)

        qr_window = tk.Toplevel(self.root)
        qr_window.title("СБП: QR-код")
        qr_window.geometry("360x540")
        qr_window.resizable(False, False)
        qr_window.configure(bg=self.card_color)

        qr_frame = ttk.Frame(qr_window, style="Card.TFrame", padding=25)
        qr_frame.pack(fill="both", expand=True)

        ttk.Label(qr_frame, text="Отсканируйте в приложении банка", style="Card.TLabel",
                  font=("Segoe UI", 13, "bold")).pack(pady=(0, 15))

        qr_label = tk.Label(qr_frame, image=img_tk, bg=self.card_color)
        qr_label.image = img_tk
        qr_label.pack(pady=10)

        ttk.Label(qr_frame, text="Сумма: " + (self.amount_var.get() or "0") + " ₽",
                  style="Card.TLabel", font=("Segoe UI", 16, "bold")).pack(pady=15)

        def simulate_sbp_payment():
            qr_window.destroy()
            self.status_var.set(f"Отправка запроса на перевод {amount:.2f} ₽ через СБП...")
            self.status_label.config(foreground=self.accent_color)
            self.pay_btn.config(state="disabled")
            threading.Thread(target=self.run_payment_task, args=(amount,), daemon=True).start()

        ttk.Button(qr_frame, text="Я оплатил", style="Accent.TButton", command=simulate_sbp_payment).pack(fill="x",
                                                                                                          pady=(10, 8))
        ttk.Button(qr_frame, text="Открыть ссылку в браузере", style="Secondary.TButton",
                   command=lambda: webbrowser.open(self.sbp_link)).pack(fill="x", pady=5)

    def start_payment(self):
        amount_str = self.amount_var.get().strip()

        try:
            amount = float(amount_str.replace(",", "."))
            if amount <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Ошибка ввода", "Пожалуйста, введите корректную сумму больше нуля.")
            return

        if self.payment_method.get() == "card":
            card_digits = re.sub(r'\D', '', self.card_var.get())
            exp = self.exp_var.get().strip()
            cvc = self.cvc_var.get()
            name = self.name_var.get().strip()

            if len(card_digits) != 16:
                messagebox.showerror("Ошибка ввода", "Номер карты должен содержать 16 цифр.")
                return

            if "/" in exp:
                part1, part2 = exp.split("/")
                if int(part1) > 12 and int(part2) <= 12:
                    exp = f"{part2}/{part1}"
                    self.exp_var.set(exp)

            if not re.match(r"^(0[1-9]|1[0-2])/\d{2}$", exp):
                messagebox.showerror("Ошибка ввода", "Неверный срок действия. Формат ММ/ГГ (например, 11/23).")
                return

            if len(cvc) != 3 or not cvc.isdigit():
                messagebox.showerror("Ошибка ввода", "CVC код должен состоять из 3 цифр.")
                return

            if not name:
                messagebox.showerror("Ошибка ввода", "Введите имя держателя карты.")
                return

            self.status_var.set(f"Отправка запроса на перевод {amount:.2f} ₽ в банк...")
            self.status_label.config(foreground=self.accent_color)
            self.pay_btn.config(state="disabled")

            threading.Thread(target=self.run_payment_task, args=(amount,), daemon=True).start()

        else:
            self.show_qr_window()

    def run_payment_task(self, amount):
        try:
            result = asyncio.run(self.fake_bank_api_request(amount))
            self.root.after(0, lambda r=result: self.on_payment_success(r))
        except Exception as e:
            self.root.after(0, lambda err=e: self.on_payment_error(err))

    async def fake_bank_api_request(self, amount):
        await asyncio.sleep(2)
        import random
        if random.random() > 0.2:
            return f"Успешно переведено {amount:.2f} ₽. Транзакция #123456"
        else:
            raise Exception("Недостаточно средств на карте")

    def on_payment_success(self, message):
        self.status_var.set(message)
        self.status_label.config(foreground="#22C55E")
        self.pay_btn.config(state="normal")
        messagebox.showinfo("Успех", message)

        self.card_var.set("")
        self.exp_var.set("")
        self.cvc_var.set("")
        self.amount_var.set("")

    def on_payment_error(self, error):
        self.status_var.set("Ошибка перевода")
        self.status_label.config(foreground="#EF4444")
        self.pay_btn.config(state="normal")
        messagebox.showerror("Отказ банка", str(error))


if __name__ == "__main__":
    root = tk.Tk()
    app = PaymentApp(root)
    root.mainloop()