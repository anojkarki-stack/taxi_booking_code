
import tkinter as tk
from tkinter import ttk
import re
import traceback

from database import initialize_database
from auth import login_user, register_user

from ui import (
    BG,
    NAVY,
    WHITE,
    GREY,
    BLUE,
    GREEN,
    LIGHT_BLUE,
    style,
    action_button
)


def show_popup(parent, title, message, color=GREEN, on_close=None):

    popup = tk.Toplevel(parent)
    popup.title(title)
    popup.geometry("380x220")
    popup.configure(bg=WHITE)
    popup.transient(parent)
    popup.grab_set()
    popup.resizable(False, False)

    tk.Label(
        popup,
        text="✓" if color == GREEN else "!",
        font=("Segoe UI", 32, "bold"),
        fg=color,
        bg=WHITE
    ).pack(pady=(12, 0))

    tk.Label(
        popup,
        text=title,
        font=("Segoe UI", 16, "bold"),
        fg=NAVY,
        bg=WHITE
    ).pack(pady=5)

    tk.Label(
        popup,
        text=message,
        font=("Segoe UI", 10),
        fg=GREY,
        bg=WHITE,
        wraplength=330,
        justify="center"
    ).pack(pady=5)

    def close_popup():

        popup.grab_release()
        popup.destroy()

        if on_close:
            on_close()

    tk.Button(
        popup,
        text="OK",
        command=close_popup,
        bg=BLUE,
        fg=WHITE,
        width=12,
        relief="flat"
    ).pack(pady=12)

    popup.protocol("WM_DELETE_WINDOW", close_popup)

    popup.update_idletasks()

    x = parent.winfo_rootx() + (
        parent.winfo_width() - 380
    ) // 2

    y = parent.winfo_rooty() + (
        parent.winfo_height() - 220
    ) // 2

    popup.geometry(f"380x220+{x}+{y}")

    return popup


class RideNowApp:

    def __init__(self, root):

        self.root = root

        self.root.title("RideNow - Taxi Booking Nepal")
        self.root.geometry("1000x700")
        self.root.minsize(900, 620)

        style()

        self.home()

    # CLEAR SCREEN

    def clear(self):

        for widget in self.root.winfo_children():
            widget.destroy()

    # HOME SCREEN

    def home(self):

        self.clear()
        self.root.configure(bg=BG)

        top = tk.Frame(
            self.root,
            bg=NAVY,
            height=80
        )

        top.pack(fill="x")
        top.pack_propagate(False)

        tk.Label(
            top,
            text="🚕 RideNow",
            bg=NAVY,
            fg=WHITE,
            font=("Segoe UI", 25, "bold")
        ).pack(side="left", padx=35, pady=15)

        tk.Label(
            top,
            text="YOUR RIDE. YOUR WAY.",
            bg=NAVY,
            fg="#DCE8FF",
            font=("Segoe UI", 10, "bold")
        ).pack(side="right", padx=35)

        body = tk.Frame(
            self.root,
            bg=BG
        )

        body.pack(
            fill="both",
            expand=True,
            padx=55,
            pady=45
        )

        left = tk.Frame(
            body,
            bg=BG
        )

        left.pack(
            side="left",
            fill="both",
            expand=True
        )

        tk.Label(
            left,
            text="Move around\nNepal with ease.",
            bg=BG,
            fg=NAVY,
            justify="left",
            font=("Segoe UI", 34, "bold")
        ).pack(anchor="w", pady=(35, 10))

        tk.Label(
            left,
            text="Book a reliable taxi, choose your destination\n"
                 "and follow your ride with RideNow.",
            bg=BG,
            fg=GREY,
            justify="left",
            font=("Segoe UI", 13)
        ).pack(anchor="w")

        tk.Label(
            left,
            text="🚕       🚖       🚘",
            bg=LIGHT_BLUE,
            fg=BLUE,
            font=("Segoe UI", 30)
        ).pack(
            anchor="w",
            pady=30,
            ipadx=20,
            ipady=25
        )

        tk.Label(
            left,
            text="Simple booking  •  Nepal map  •  NPR fares",
            bg=BG,
            fg=BLUE,
            font=("Segoe UI", 10, "bold")
        ).pack(anchor="w")

        card = tk.Frame(
            body,
            bg=WHITE,
            highlightbackground="#DCE5F2",
            highlightthickness=1,
            padx=28,
            pady=28
        )

        card.pack(
            side="right",
            padx=(35, 0),
            pady=35
        )

        tk.Label(
            card,
            text="Welcome to RideNow",
            bg=WHITE,
            fg=NAVY,
            font=("Segoe UI", 19, "bold")
        ).pack(pady=(5, 8))

        tk.Label(
            card,
            text="Choose an option to continue",
            bg=WHITE,
            fg=GREY
        ).pack(pady=(0, 22))

        action_button(
            card,
            "Login",
            self.login_screen
        ).pack(fill="x", pady=7)

        action_button(
            card,
            "Create Customer / Driver Account",
            self.register_screen,
            GREEN
        ).pack(fill="x", pady=7)

        action_button(
            card,
            "Admin Login",
            self.login_screen,
            NAVY
        ).pack(fill="x", pady=7)

        tk.Button(
            card,
            text="Exit",
            command=self.root.destroy,
            bg=WHITE,
            fg=GREY,
            relief="flat"
        ).pack(pady=(15, 0))

        tk.Label(
            self.root,
            text="RideNow Nepal | All fares displayed in NPR",
            bg=BG,
            fg=GREY
        ).pack(pady=12)

    # LOGIN SCREEN

    def login_screen(self):

        self.clear()
        self.root.configure(bg=BG)

        card = tk.Frame(
            self.root,
            bg=WHITE,
            padx=40,
            pady=30,
            highlightbackground="#DCE5F2",
            highlightthickness=1
        )

        card.place(
            relx=0.5,
            rely=0.5,
            anchor="center"
        )

        tk.Label(
            card,
            text="RideNow Login",
            bg=WHITE,
            fg=NAVY,
            font=("Segoe UI", 23, "bold")
        ).pack(pady=(0, 5))

        tk.Label(
            card,
            text="Sign in to continue",
            bg=WHITE,
            fg=GREY
        ).pack(pady=(0, 20))

        tk.Label(
            card,
            text="Email address",
            bg=WHITE,
            fg=NAVY
        ).pack(anchor="w")

        email = ttk.Entry(
            card,
            width=38
        )

        email.pack(pady=(5, 12))

        tk.Label(
            card,
            text="Password",
            bg=WHITE,
            fg=NAVY
        ).pack(anchor="w")

        password = ttk.Entry(
            card,
            width=38,
            show="*"
        )

        password.pack(pady=(5, 18))

        def submit():

            email_value = email.get().strip().lower()
            password_value = password.get()

            if not email_value or not password_value:

                show_popup(
                    self.root,
                    "Missing Details",
                    "Enter your email and password.",
                    "#D97706"
                )

                return

            try:

                user, login_message = login_user(
                    email_value,
                    password_value
                )

            except Exception as error:

                print("LOGIN ERROR:", repr(error))
                traceback.print_exc()

                show_popup(
                    self.root,
                    "Login Error",
                    str(error),
                    "#DC2626"
                )

                return

            if not user:

                show_popup(
                    self.root,
                    "Login Failed",
                    login_message or "Incorrect email or password.",
                    "#DC2626"
                )

                return

            if not isinstance(user, dict):

                show_popup(
                    self.root,
                    "Login Error",
                    "Invalid user information. Check auth.py.",
                    "#DC2626"
                )

                return

            user_role = str(
                user.get("role", "")
            ).strip().lower()

            driver_status = str(
                user.get("driver_status") or ""
            ).strip().lower()

            print("LOGIN USER:", user.get("email"))
            print("LOGIN ROLE:", user_role)
            print("DRIVER STATUS:", driver_status)

            # CUSTOMER LOGIN
            # No admin approval required

            if user_role == "customer":

                pass

            # DRIVER LOGIN
            # Admin approval required

            elif user_role == "driver":

                if driver_status == "pending":

                    show_popup(
                        self.root,
                        "Driver Approval",
                        "Your driver account is waiting for admin approval.",
                        "#D97706"
                    )

                    return

                if driver_status != "approved":

                    show_popup(
                        self.root,
                        "Driver Account",
                        "Your driver account is blocked or not approved.",
                        "#DC2626"
                    )

                    return

            # ADMIN LOGIN

            elif user_role == "admin":

                pass

            else:

                show_popup(
                    self.root,
                    "Account Error",
                    "Unknown account type. Contact the administrator.",
                    "#DC2626"
                )

                return

            show_popup(
                self.root,
                "Login Successful",
                "Welcome to RideNow!",
                GREEN,
                on_close=lambda: self.open_dashboard(user)
            )

        action_button(
            card,
            "LOGIN",
            submit
        ).pack(fill="x", pady=5)

        tk.Button(
            card,
            text="Back to Home",
            command=self.home,
            bg=WHITE,
            fg=BLUE,
            relief="flat"
        ).pack(pady=10)

    # REGISTRATION SCREEN

    def register_screen(self):

        self.clear()
        self.root.configure(bg=BG)

        card = tk.Frame(
            self.root,
            bg=WHITE,
            padx=35,
            pady=22,
            highlightbackground="#DCE5F2",
            highlightthickness=1
        )

        card.place(
            relx=0.5,
            rely=0.5,
            anchor="center"
        )

        tk.Label(
            card,
            text="Create RideNow Account",
            bg=WHITE,
            fg=NAVY,
            font=("Segoe UI", 21, "bold")
        ).pack(pady=(0, 12))

        fields = {}

        for label in (
            "Full name",
            "Email",
            "Phone",
            "Password"
        ):

            tk.Label(
                card,
                text=label,
                bg=WHITE,
                fg=NAVY
            ).pack(anchor="w")

            entry = ttk.Entry(
                card,
                width=42,
                show="*" if label == "Password" else ""
            )

            entry.pack(pady=(3, 8))

            fields[label] = entry

        tk.Label(
            card,
            text="Account type",
            bg=WHITE,
            fg=NAVY
        ).pack(anchor="w")

        role = ttk.Combobox(
            card,
            values=["customer", "driver"],
            state="readonly",
            width=39
        )

        role.set("customer")
        role.pack(pady=(3, 8))

        tk.Label(
            card,
            text="Vehicle type (drivers only)",
            bg=WHITE,
            fg=NAVY
        ).pack(anchor="w")

        vehicle = ttk.Combobox(
            card,
            values=["Mini", "Sedan", "SUV"],
            state="readonly",
            width=39
        )

        vehicle.set("Mini")
        vehicle.pack(pady=(3, 8))

        tk.Label(
            card,
            text="Vehicle number (drivers only)",
            bg=WHITE,
            fg=NAVY
        ).pack(anchor="w")

        number = ttk.Entry(
            card,
            width=42
        )

        number.pack(pady=(3, 12))

        def submit():

            name = fields["Full name"].get().strip()

            email_value = (
                fields["Email"].get().strip().lower()
            )

            phone = fields["Phone"].get().strip()

            password_value = fields["Password"].get()

            selected_role = role.get().strip().lower()

            if not all((
                name,
                email_value,
                phone,
                password_value
            )):

                show_popup(
                    self.root,
                    "Missing Details",
                    "Please complete all required fields.",
                    "#D97706"
                )

                return

            if not re.match(
                r"^[^@\s]+@[^@\s]+\.[^@\s]+$",
                email_value
            ):

                show_popup(
                    self.root,
                    "Invalid Email",
                    "Please enter a valid email address.",
                    "#D97706"
                )

                return

            if len(password_value) < 6:

                show_popup(
                    self.root,
                    "Password",
                    "Password must contain at least 6 characters.",
                    "#D97706"
                )

                return

            if selected_role not in (
                "customer",
                "driver"
            ):

                show_popup(
                    self.root,
                    "Account Type",
                    "Please select a valid account type.",
                    "#D97706"
                )

                return

            vehicle_number = number.get().strip()

            if selected_role == "driver":

                if not vehicle_number:

                    show_popup(
                        self.root,
                        "Vehicle Details",
                        "Please enter your vehicle number.",
                        "#D97706"
                    )

                    return

                vehicle_type = vehicle.get()

            else:

                vehicle_type = None
                vehicle_number = None

            try:

                success, result = register_user(
                    name,
                    email_value,
                    phone,
                    password_value,
                    selected_role,
                    vehicle_type,
                    vehicle_number
                )

                if success:

                    if selected_role == "customer":

                        success_message = (
                            "Your customer account has been "
                            "created successfully.\n"
                            "You can now log in immediately."
                        )

                    else:

                        success_message = (
                            "Your driver account has been created.\n"
                            "Please wait for admin approval "
                            "before logging in."
                        )

                    show_popup(
                        self.root,
                        "Registration Successful",
                        success_message,
                        GREEN,
                        on_close=self.login_screen
                    )

                else:

                    show_popup(
                        self.root,
                        "Registration Error",
                        result,
                        "#DC2626"
                    )

            except Exception as error:

                print(
                    "REGISTRATION ERROR:",
                    repr(error)
                )

                traceback.print_exc()

                show_popup(
                    self.root,
                    "Registration Error",
                    str(error),
                    "#DC2626"
                )

        action_button(
            card,
            "CREATE ACCOUNT",
            submit,
            GREEN
        ).pack(fill="x", pady=4)

        tk.Button(
            card,
            text="Back to Home",
            command=self.home,
            bg=WHITE,
            fg=BLUE,
            relief="flat"
        ).pack(pady=5)

    # OPEN DASHBOARD

    def open_dashboard(self, user):

        try:

            self.clear()

            user_role = str(
                user.get("role", "")
            ).strip().lower()

            if user_role == "customer":

                from customer import CustomerDashboard

                CustomerDashboard(
                    self.root,
                    user
                )

            elif user_role == "driver":

                from driver import DriverDashboard

                DriverDashboard(
                    self.root,
                    user
                )

            elif user_role == "admin":

                from admin import AdminDashboard

                AdminDashboard(
                    self.root,
                    user
                )

            else:

                show_popup(
                    self.root,
                    "Account Error",
                    "Unknown account type.",
                    "#DC2626"
                )

        except Exception as error:

            print(
                "DASHBOARD ERROR:",
                repr(error)
            )

            traceback.print_exc()

            show_popup(
                self.root,
                "Dashboard Error",
                "The dashboard could not open.\n" + str(error),
                "#DC2626"
            )


if __name__ == "__main__":

    try:

        initialize_database()

        root = tk.Tk()

        app = RideNowApp(root)

        root.mainloop()

    except Exception:

        traceback.print_exc()

        input("Press Enter to close...")
