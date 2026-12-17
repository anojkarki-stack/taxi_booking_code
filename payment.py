"""Payment system for RideNow.

IMPORTANT: this is a SIMULATED payment system for a student project.
No real money moves. Real eSewa / Khalti / card payments need a merchant
account and their official gateway APIs. Card numbers, PINs and CVVs typed
into the dialog are checked and then thrown away - only the method, the
amount and a reference number are saved in the database.
"""

import random
import re
import tkinter as tk
from datetime import datetime
from tkinter import ttk

from database import run_query
from ui import BG, WHITE, NAVY, BLUE, GREY, GREEN, money

PAYMENT_METHODS = ["Cash", "eSewa", "Khalti", "Card"]
RED = "#DC2626"


# ------------------------------------------------------------
# DATABASE HELPERS
# ------------------------------------------------------------
def make_reference(prefix="RN"):
    return "{}{}{:04X}".format(
        prefix,
        datetime.now().strftime("%y%m%d%H%M%S"),
        random.randint(0, 0xFFFF),
    )


def record_payment(booking_id, customer_id, method, amount, status, reference):
    run_query(
        """
        INSERT INTO payments
            (booking_id, customer_id, method, amount, status, reference)
        VALUES (%s, %s, %s, %s, %s, %s)
        """,
        (booking_id, customer_id, method, amount, status, reference),
    )


def mark_cash_paid(booking_id):
    """Driver collected cash at the end of the ride."""
    booking = run_query(
        """
        SELECT customer_id, fare FROM bookings
        WHERE id=%s AND payment_method='Cash' AND payment_status='unpaid'
        """,
        (booking_id,),
        fetch=True,
        one=True,
    )
    if not booking:
        return False

    run_query(
        "UPDATE bookings SET payment_status='paid' WHERE id=%s",
        (booking_id,),
    )
    record_payment(
        booking_id,
        booking["customer_id"],
        "Cash",
        booking["fare"],
        "paid",
        make_reference("CASH"),
    )
    return True


def refund_booking(booking_id):
    """Refund a prepaid booking that was cancelled or rejected.

    Safe to call more than once: it only acts on bookings that are
    still 'paid' and are cancelled/rejected.
    """
    run_query(
        """
        UPDATE bookings SET payment_status='refunded'
        WHERE id=%s AND payment_status='paid'
          AND payment_method <> 'Cash'
          AND status IN ('cancelled','rejected')
        """,
        (booking_id,),
    )
    row = run_query(
        "SELECT payment_status FROM bookings WHERE id=%s",
        (booking_id,),
        fetch=True,
        one=True,
    )
    if row and row["payment_status"] == "refunded":
        run_query(
            """
            UPDATE payments SET status='refunded'
            WHERE booking_id=%s AND status='paid'
            """,
            (booking_id,),
        )
        return True
    return False


def payment_text(method, status):
    """Short text for the tables, e.g. 'eSewa - Paid'."""
    return "{} - {}".format(method or "Cash", (status or "unpaid").capitalize())


# ------------------------------------------------------------
# VALIDATION
# ------------------------------------------------------------
def luhn_ok(number):
    total = 0
    for i, ch in enumerate(reversed(number)):
        digit = int(ch)
        if i % 2 == 1:
            digit *= 2
            if digit > 9:
                digit -= 9
        total += digit
    return total % 10 == 0


def check_wallet(mobile, pin):
    if not re.fullmatch(r"9[78]\d{8}", mobile):
        return "Enter a valid 10-digit Nepali mobile number (98... or 97...)."
    if not re.fullmatch(r"\d{4,6}", pin):
        return "Wallet PIN must be 4 to 6 digits."
    return None


def check_card(number, expiry, cvv):
    number = number.replace(" ", "")
    if not (number.isdigit() and 13 <= len(number) <= 19 and luhn_ok(number)):
        return "Enter a valid card number."
    match = re.fullmatch(r"(\d{2})/(\d{2})", expiry)
    if not match:
        return "Enter expiry as MM/YY."
    month, year = int(match.group(1)), 2000 + int(match.group(2))
    now = datetime.now()
    if not 1 <= month <= 12 or (year, month) < (now.year, now.month):
        return "This card has expired."
    if not re.fullmatch(r"\d{3,4}", cvv):
        return "Enter a valid CVV."
    return None


# ------------------------------------------------------------
# PAYMENT DIALOG
# ------------------------------------------------------------
class PaymentDialog:
    """Modal dialog. Use pay() -> (paid: bool, reference: str | None)."""

    def __init__(self, parent, method, amount):
        self.method = method
        self.amount = amount
        self.reference = None
        self.fields = {}

        self.win = tk.Toplevel(parent)
        self.win.title("RideNow - Pay with " + method)
        self.win.configure(bg=WHITE)
        self.win.transient(parent)
        self.win.resizable(False, False)

        tk.Label(
            self.win, text="Pay with " + method,
            font=("Segoe UI", 16, "bold"), bg=WHITE, fg=NAVY,
        ).pack(padx=30, pady=(22, 2))

        tk.Label(
            self.win, text=money(amount),
            font=("Segoe UI", 22, "bold"), bg=WHITE, fg=BLUE,
        ).pack(pady=(0, 6))

        tk.Label(
            self.win,
            text="Demo payment - no real money is charged.",
            font=("Segoe UI", 9), bg=WHITE, fg=GREY,
        ).pack(pady=(0, 10))

        form = tk.Frame(self.win, bg=WHITE)
        form.pack(padx=30, fill="x")

        if method == "Card":
            self._field(form, "Card number", "number")
            row = tk.Frame(form, bg=WHITE)
            row.pack(fill="x")
            left = tk.Frame(row, bg=WHITE)
            left.pack(side="left", fill="x", expand=True, padx=(0, 6))
            right = tk.Frame(row, bg=WHITE)
            right.pack(side="left", fill="x", expand=True, padx=(6, 0))
            self._field(left, "Expiry (MM/YY)", "expiry")
            self._field(right, "CVV", "cvv", secret=True)
        else:
            self._field(form, method + " mobile number", "mobile")
            self._field(form, method + " PIN", "pin", secret=True)

        self.error = tk.Label(
            self.win, text="", bg=WHITE, fg=RED,
            font=("Segoe UI", 9), wraplength=320,
        )
        self.error.pack(pady=(6, 0))

        buttons = tk.Frame(self.win, bg=WHITE)
        buttons.pack(pady=(8, 22))

        self.pay_button = tk.Button(
            buttons, text="Pay " + money(amount), command=self.submit,
            bg=GREEN, fg=WHITE, font=("Segoe UI", 10, "bold"),
            relief="flat", cursor="hand2", padx=16, pady=8,
        )
        self.pay_button.pack(side="left", padx=6)

        tk.Button(
            buttons, text="Cancel", command=self.cancel,
            bg="#64748B", fg=WHITE, font=("Segoe UI", 10, "bold"),
            relief="flat", cursor="hand2", padx=16, pady=8,
        ).pack(side="left", padx=6)

        self.win.protocol("WM_DELETE_WINDOW", self.cancel)
        self.win.update_idletasks()
        self.win.wait_visibility()
        self.win.grab_set()

        first = next(iter(self.fields.values()))
        first.focus_set()
        self.win.bind("<Return>", lambda e: self.submit())

    def _field(self, parent, label, key, secret=False):
        tk.Label(
            parent, text=label, bg=WHITE, fg=NAVY,
            font=("Segoe UI", 10, "bold"),
        ).pack(anchor="w", pady=(4, 2))
        entry = ttk.Entry(parent, width=34, show="*" if secret else "")
        entry.pack(fill="x", pady=(0, 4))
        self.fields[key] = entry

    def submit(self):
        values = {k: v.get().strip() for k, v in self.fields.items()}

        if self.method == "Card":
            problem = check_card(
                values["number"], values["expiry"], values["cvv"]
            )
        else:
            problem = check_wallet(values["mobile"], values["pin"])

        if problem:
            self.error.config(text=problem)
            return

        self.pay_button.config(state="disabled", text="Processing...")
        self.reference = make_reference(self.method[:2].upper())

        # sensitive values are discarded here - never stored
        for entry in self.fields.values():
            entry.delete(0, tk.END)

        self.win.after(700, self.win.destroy)

    def cancel(self):
        self.reference = None
        self.win.destroy()

    def pay(self):
        self.win.wait_window()
        return (self.reference is not None), self.reference


def process_payment(parent, method, amount):
    """Cash needs no dialog. Other methods open the payment dialog."""
    if method == "Cash":
        return True, None
    return PaymentDialog(parent, method, amount).pay()
