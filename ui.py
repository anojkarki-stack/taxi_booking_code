import tkinter as tk
from tkinter import ttk

BG = "#F3F6FB"
NAVY = "#14213D"
WHITE = "#FFFFFF"
GREY = "#64748B"
BLUE = "#2563EB"
GREEN = "#16A34A"
LIGHT_BLUE = "#DBEAFE"


def style():
    s = ttk.Style()
    s.theme_use("clam")

    s.configure(
        "TButton",
        font=("Segoe UI", 10, "bold"),
        padding=8
    )

    s.configure(
        "TLabel",
        font=("Segoe UI", 10),
        foreground=NAVY
    )

    s.configure("TEntry", padding=7)
    s.configure("TCombobox", padding=7)
    s.configure("Treeview", rowheight=28, font=("Segoe UI", 9))

    s.configure(
        "Treeview.Heading",
        font=("Segoe UI", 9, "bold")
    )


def action_button(parent, text, command, color=BLUE):
    return tk.Button(
        parent,
        text=text,
        command=command,
        bg=color,
        fg=WHITE,
        activebackground=NAVY,
        activeforeground=WHITE,
        font=("Segoe UI", 10, "bold"),
        relief="flat",
        cursor="hand2",
        padx=12,
        pady=9
    )


def money(amount):
    return f"NPR {float(amount or 0):,.2f}"