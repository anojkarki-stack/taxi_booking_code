import tkinter as tk
from tkinter import ttk

from database import run_query
from ui import money
from payment import payment_text


class AdminDashboard:

    def __init__(self, root, user):
        self.root = root
        self.user = user
        self.current_view = "users"

        self.show_dashboard()
    def clear_screen(self):

        for widget in self.root.winfo_children():
            widget.destroy()
    def show_message(self, title, message, color="#2563EB"):

        popup = tk.Toplevel(self.root)

        popup.title(title)
        popup.geometry("420x220")
        popup.configure(bg="white")
        popup.transient(self.root)
        popup.grab_set()
        popup.resizable(False, False)

        tk.Label(
            popup,
            text=title,
            font=("Segoe UI", 16, "bold"),
            bg="white",
            fg=color
        ).pack(pady=(22, 10))

        tk.Label(
            popup,
            text=message,
            font=("Segoe UI", 10),
            bg="white",
            fg="#14213D",
            wraplength=370,
            justify="center"
        ).pack(padx=15, pady=10)

        tk.Button(
            popup,
            text="OK",
            command=popup.destroy,
            bg="#2563EB",
            fg="white",
            font=("Segoe UI", 10, "bold"),
            width=12,
            relief="flat",
            cursor="hand2"
        ).pack(pady=12)

        self.root.wait_window(popup)
    def ask_confirmation(self, title, message):

        result = {"confirmed": False}

        popup = tk.Toplevel(self.root)

        popup.title(title)
        popup.geometry("420x200")
        popup.configure(bg="white")
        popup.transient(self.root)
        popup.grab_set()
        popup.resizable(False, False)

        tk.Label(
            popup,
            text=title,
            font=("Segoe UI", 16, "bold"),
            bg="white",
            fg="#14213D"
        ).pack(pady=(20, 10))

        tk.Label(
            popup,
            text=message,
            font=("Segoe UI", 10),
            bg="white",
            fg="#14213D",
            wraplength=370
        ).pack(pady=10)

        buttons = tk.Frame(popup, bg="white")
        buttons.pack(pady=15)

        def confirm():
            result["confirmed"] = True
            popup.destroy()

        tk.Button(
            buttons,
            text="Yes",
            command=confirm,
            bg="#16A34A",
            fg="white",
            width=12,
            relief="flat"
        ).pack(side="left", padx=8)

        tk.Button(
            buttons,
            text="No",
            command=popup.destroy,
            bg="#64748B",
            fg="white",
            width=12,
            relief="flat"
        ).pack(side="left", padx=8)

        self.root.wait_window(popup)

        return result["confirmed"]
    def show_dashboard(self):

        self.clear_screen()

        self.root.title("RideNow - Admin Dashboard")
        self.root.geometry("1200x750")
        self.root.configure(bg="#101820")

        main = tk.Frame(
            self.root,
            bg="#101820"
        )

        main.pack(fill="both", expand=True)

        tk.Label(
            main,
            text="RideNow Admin Dashboard",
            font=("Arial", 24, "bold"),
            fg="#00D084",
            bg="#101820"
        ).pack(pady=20)

        tk.Label(
            main,
            text="Welcome, Administrator",
            font=("Arial", 14),
            fg="white",
            bg="#101820"
        ).pack()

        buttons = tk.Frame(
            main,
            bg="#101820"
        )

        buttons.pack(pady=15)

        tk.Button(
            buttons,
            text="Approve Driver",
            width=16,
            command=self.approve_driver
        ).grid(row=0, column=0, padx=5)

        tk.Button(
            buttons,
            text="Block Driver",
            width=16,
            command=self.block_driver
        ).grid(row=0, column=1, padx=5)

        tk.Button(
            buttons,
            text="Unblock Driver",
            width=16,
            command=self.unblock_driver
        ).grid(row=0, column=2, padx=5)

        tk.Button(
            buttons,
            text="View Users",
            width=13,
            command=self.show_users
        ).grid(row=0, column=3, padx=5)

        tk.Button(
            buttons,
            text="View Bookings",
            width=13,
            command=self.show_bookings
        ).grid(row=0, column=4, padx=5)

        tk.Button(
            buttons,
            text="Refresh",
            width=12,
            command=self.refresh_data
        ).grid(row=0, column=5, padx=5)

        tk.Button(
            buttons,
            text="Logout",
            width=12,
            command=self.logout
        ).grid(row=0, column=6, padx=5)

        self.table_frame = tk.Frame(
            main,
            bg="white"
        )

        self.table_frame.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=20
        )

        self.show_users()
    def clear_table(self):

        for widget in self.table_frame.winfo_children():
            widget.destroy()
    def create_table(self, columns, headings, widths):

        self.tree = ttk.Treeview(
            self.table_frame,
            columns=columns,
            show="headings",
            height=16
        )

        for col in columns:

            self.tree.heading(
                col,
                text=headings[col]
            )

            self.tree.column(
                col,
                width=widths.get(col, 125),
                anchor="center"
            )

        scrollbar_y = ttk.Scrollbar(
            self.table_frame,
            orient="vertical",
            command=self.tree.yview
        )

        scrollbar_x = ttk.Scrollbar(
            self.table_frame,
            orient="horizontal",
            command=self.tree.xview
        )

        self.tree.configure(
            yscrollcommand=scrollbar_y.set,
            xscrollcommand=scrollbar_x.set
        )

        self.tree.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        scrollbar_y.grid(
            row=0,
            column=1,
            sticky="ns"
        )

        scrollbar_x.grid(
            row=1,
            column=0,
            sticky="ew"
        )

        self.table_frame.rowconfigure(0, weight=1)
        self.table_frame.columnconfigure(0, weight=1)

        return self.tree
    def show_users(self):

        self.current_view = "users"
        self.clear_table()

        columns = (
            "id",
            "name",
            "email",
            "phone",
            "role",
            "vehicle",
            "status"
        )

        headings = {
            "id": "User ID",
            "name": "Full Name",
            "email": "Email",
            "phone": "Phone",
            "role": "Role",
            "vehicle": "Vehicle",
            "status": "Driver Status"
        }

        widths = {
            "id": 70,
            "name": 150,
            "email": 200,
            "phone": 120,
            "role": 100,
            "vehicle": 120,
            "status": 120
        }

        self.create_table(
            columns,
            headings,
            widths
        )

        self.refresh_users()

    # --------------------------------
    # REFRESH USERS
    # --------------------------------
    def refresh_users(self):

        if not hasattr(self, "tree"):
            return

        for item in self.tree.get_children():
            self.tree.delete(item)

        try:

            users = run_query(
                """
                SELECT
                    id,
                    full_name,
                    email,
                    phone,
                    role,
                    vehicle_type,
                    driver_status
                FROM users
                ORDER BY id DESC
                """,
                fetch=True
            )

            for user in users:

                self.tree.insert(
                    "",
                    "end",
                    values=(
                        user["id"],
                        user["full_name"],
                        user["email"],
                        user["phone"],
                        user["role"],
                        user.get("vehicle_type") or "-",
                        user.get("driver_status") or "-"
                    )
                )

        except Exception as error:

            self.show_message(
                "Database Error",
                str(error),
                "#DC2626"
            )

    # --------------------------------
    # GET SELECTED USER
    # --------------------------------
    def get_selected_user(self):

        selected = self.tree.selection()

        if not selected:

            self.show_message(
                "Select User",
                "Please select a user first.",
                "#D97706"
            )

            return None

        return self.tree.item(
            selected[0]
        )["values"]

    # --------------------------------
    # APPROVE DRIVER
    # --------------------------------
    def approve_driver(self):

        user = self.get_selected_user()

        if user is None:
            return

        user_id = user[0]
        role = user[4]

        if role != "driver":

            self.show_message(
                "Invalid Selection",
                "Please select a driver.",
                "#D97706"
            )

            return

        if user[6] == "approved":

            self.show_message(
                "Already Approved",
                "This driver is already approved.",
                "#D97706"
            )

            return

        confirm = self.ask_confirmation(
            "Approve Driver",
            "Are you sure you want to approve this driver?"
        )

        if not confirm:
            return

        try:

            run_query(
                """
                UPDATE users
                SET driver_status = 'approved'
                WHERE id = %s AND role = 'driver'
                """,
                (user_id,)
            )

            self.show_message(
                "RideNow",
                "Driver approved successfully.",
                "#16A34A"
            )

            self.refresh_data()

        except Exception as error:

            self.show_message(
                "Error",
                str(error),
                "#DC2626"
            )

    # --------------------------------
    # BLOCK DRIVER
    # --------------------------------
    def block_driver(self):

        user = self.get_selected_user()

        if user is None:
            return

        user_id = user[0]

        if user[4] != "driver":

            self.show_message(
                "Invalid Selection",
                "Please select a driver.",
                "#D97706"
            )

            return

        if user[6] == "blocked":

            self.show_message(
                "Already Blocked",
                "This driver is already blocked.",
                "#D97706"
            )

            return

        confirm = self.ask_confirmation(
            "Block Driver",
            "Are you sure you want to block this driver?"
        )

        if not confirm:
            return

        try:

            run_query(
                """
                UPDATE users
                SET driver_status = 'blocked'
                WHERE id = %s AND role = 'driver'
                """,
                (user_id,)
            )

            self.show_message(
                "RideNow",
                "Driver blocked successfully.",
                "#16A34A"
            )

            self.refresh_data()

        except Exception as error:

            self.show_message(
                "Error",
                str(error),
                "#DC2626"
            )

    # --------------------------------
    # UNBLOCK DRIVER
    # --------------------------------
    def unblock_driver(self):

        user = self.get_selected_user()

        if user is None:
            return

        user_id = user[0]

        if user[4] != "driver":

            self.show_message(
                "Invalid Selection",
                "Please select a driver.",
                "#D97706"
            )

            return

        if user[6] == "approved":

            self.show_message(
                "Already Active",
                "This driver is already approved.",
                "#D97706"
            )

            return

        if user[6] != "blocked":

            self.show_message(
                "Cannot Unblock",
                "Only blocked drivers can be unblocked.",
                "#D97706"
            )

            return

        confirm = self.ask_confirmation(
            "Unblock Driver",
            "Are you sure you want to unblock this driver?"
        )

        if not confirm:
            return

        try:

            run_query(
                """
                UPDATE users
                SET driver_status = 'approved'
                WHERE id = %s AND role = 'driver'
                """,
                (user_id,)
            )

            self.show_message(
                "RideNow",
                "Driver unblocked successfully.",
                "#16A34A"
            )

            self.refresh_data()

        except Exception as error:

            self.show_message(
                "Error",
                str(error),
                "#DC2626"
            )

    # --------------------------------
    # SHOW BOOKINGS
    # --------------------------------
    def show_bookings(self):

        self.current_view = "bookings"
        self.clear_table()

        columns = (
            "id",
            "customer",
            "driver",
            "pickup",
            "destination",
            "fare",
            "payment",
            "status"
        )

        headings = {
            "id": "Booking ID",
            "customer": "Customer",
            "driver": "Driver",
            "pickup": "Pickup",
            "destination": "Destination",
            "fare": "Fare",
            "payment": "Payment",
            "status": "Status"
        }

        widths = {
            "id": 80,
            "customer": 140,
            "driver": 140,
            "pickup": 180,
            "destination": 180,
            "fare": 120,
            "payment": 130,
            "status": 110
        }

        self.create_table(
            columns,
            headings,
            widths
        )

        self.refresh_bookings()

    # --------------------------------
    # REFRESH BOOKINGS
    # --------------------------------
    def refresh_bookings(self):

        if not hasattr(self, "tree"):
            return

        for item in self.tree.get_children():
            self.tree.delete(item)

        try:

            bookings = run_query(
                """
                SELECT
                    b.id,
                    c.full_name AS customer,
                    d.full_name AS driver,
                    b.pickup,
                    b.destination,
                    b.fare,
                    b.payment_method,
                    b.payment_status,
                    b.status
                FROM bookings b
                JOIN users c ON b.customer_id = c.id
                LEFT JOIN users d ON b.driver_id = d.id
                ORDER BY b.id DESC
                """,
                fetch=True
            )

            for booking in bookings:

                self.tree.insert(
                    "",
                    "end",
                    values=(
                        booking["id"],
                        booking["customer"],
                        booking["driver"] or "Not Assigned",
                        booking["pickup"],
                        booking["destination"],
                        money(booking["fare"]),
                        payment_text(
                            booking["payment_method"],
                            booking["payment_status"]
                        ),
                        booking["status"].capitalize()
                    )
                )

        except Exception as error:

            self.show_message(
                "Database Error",
                str(error),
                "#DC2626"
            )

    # --------------------------------
    # REFRESH CURRENT VIEW
    # --------------------------------
    def refresh_data(self):

        if self.current_view == "users":
            self.refresh_users()

        elif self.current_view == "bookings":
            self.refresh_bookings()

    # --------------------------------
    # LOGOUT
    # --------------------------------
    def logout(self):

        self.clear_screen()

        from main import RideNowApp

        RideNowApp(self.root)