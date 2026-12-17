
import tkinter as tk
from tkinter import ttk

from database import run_query
from booking import BookingWindow
from ui import money
from payment import payment_text, refund_booking


class CustomerDashboard:

    def __init__(self, root, user):
        self.root = root
        self.user = user

        self.show_dashboard()

    def clear_screen(self):

        for widget in self.root.winfo_children():
            widget.destroy()

    def show_dashboard(self):

        self.clear_screen()

        self.root.title("RideNow - Customer Dashboard")
        self.root.geometry("1100x700")
        self.root.configure(bg="#101820")

        main = tk.Frame(
            self.root,
            bg="#101820"
        )

        main.pack(fill="both", expand=True)

        tk.Label(
            main,
            text="RideNow Customer Dashboard",
            font=("Arial", 24, "bold"),
            fg="#00D084",
            bg="#101820"
        ).pack(pady=20)

        tk.Label(
            main,
            text="Welcome, " + self.user["full_name"],
            font=("Arial", 14),
            fg="white",
            bg="#101820"
        ).pack(pady=5)

        buttons = tk.Frame(
            main,
            bg="#101820"
        )

        buttons.pack(pady=15)

        tk.Button(
            buttons,
            text="Book a Taxi",
            width=18,
            bg="#00D084",
            fg="black",
            font=("Arial", 10, "bold"),
            command=self.book_taxi
        ).grid(row=0, column=0, padx=8)

        tk.Button(
            buttons,
            text="Cancel Selected Booking",
            width=22,
            command=self.cancel_booking
        ).grid(row=0, column=1, padx=8)

        tk.Button(
            buttons,
            text="Refresh",
            width=12,
            command=self.refresh_bookings
        ).grid(row=0, column=2, padx=8)

        tk.Button(
            buttons,
            text="Logout",
            width=12,
            command=self.logout
        ).grid(row=0, column=3, padx=8)

        table_frame = tk.Frame(
            main,
            bg="#101820"
        )

        table_frame.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=20
        )

        columns = (
            "id",
            "pickup",
            "destination",
            "vehicle",
            "date",
            "fare",
            "payment",
            "status"
        )

        self.tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=15
        )

        headings = {
            "id": "Booking ID",
            "pickup": "Pickup",
            "destination": "Destination",
            "vehicle": "Vehicle",
            "date": "Ride Date",
            "fare": "Fare (NPR)",
            "payment": "Payment",
            "status": "Status"
        }

        widths = {
            "id": 80,
            "pickup": 180,
            "destination": 180,
            "vehicle": 100,
            "date": 150,
            "fare": 120,
            "payment": 130,
            "status": 110
        }

        for col, heading in headings.items():

            self.tree.heading(
                col,
                text=heading
            )

            self.tree.column(
                col,
                width=widths[col],
                anchor="center"
            )

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.tree.yview
        )

        self.tree.configure(
            yscrollcommand=scrollbar.set
        )

        self.tree.pack(
            side="left",
            fill="both",
            expand=True
        )

        scrollbar.pack(
            side="right",
            fill="y"
        )

        self.tree.tag_configure(
            "pending",
            foreground="#D97706"
        )

        self.tree.tag_configure(
            "accepted",
            foreground="#2563EB"
        )

        self.tree.tag_configure(
            "completed",
            foreground="#16A34A"
        )

        self.tree.tag_configure(
            "cancelled",
            foreground="#DC2626"
        )

        self.tree.tag_configure(
            "rejected",
            foreground="#DC2626"
        )

        self.refresh_bookings()

    def show_message(
        self,
        title,
        message,
        color="#2563EB"
    ):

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

        result = {
            "confirmed": False
        }

        popup = tk.Toplevel(self.root)

        popup.title(title)
        popup.geometry("430x200")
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
            wraplength=380
        ).pack(pady=10)

        button_frame = tk.Frame(
            popup,
            bg="white"
        )

        button_frame.pack(pady=15)

        def confirm():

            result["confirmed"] = True
            popup.destroy()

        tk.Button(
            button_frame,
            text="Yes, Cancel",
            command=confirm,
            bg="#DC2626",
            fg="white",
            width=14,
            relief="flat",
            cursor="hand2"
        ).pack(side="left", padx=8)

        tk.Button(
            button_frame,
            text="Keep Booking",
            command=popup.destroy,
            bg="#64748B",
            fg="white",
            width=14,
            relief="flat",
            cursor="hand2"
        ).pack(side="left", padx=8)

        self.root.wait_window(popup)

        return result["confirmed"]

    def refresh_bookings(self):

        for item in self.tree.get_children():
            self.tree.delete(item)

        try:

            bookings = run_query(
                """
                SELECT
                    id,
                    pickup,
                    destination,
                    vehicle_type,
                    ride_date,
                    fare,
                    payment_method,
                    payment_status,
                    status
                FROM bookings
                WHERE customer_id = %s
                ORDER BY id DESC
                """,
                (self.user["id"],),
                fetch=True
            )

            for booking in bookings:

                status = booking["status"]

                ride_date = booking["ride_date"]

                if ride_date:
                    ride_date = str(ride_date)

                fare = money(booking["fare"])

                self.tree.insert(
                    "",
                    "end",
                    values=(
                        booking["id"],
                        booking["pickup"],
                        booking["destination"],
                        booking["vehicle_type"],
                        ride_date,
                        fare,
                        payment_text(
                            booking["payment_method"],
                            booking["payment_status"]
                        ),
                        status.capitalize()
                    ),
                    tags=(status,)
                )

        except Exception as error:

            self.show_message(
                "Database Error",
                str(error),
                "#DC2626"
            )

    def book_taxi(self):

        BookingWindow(
            self.root,
            self.user,
            self.refresh_bookings
        )

    def cancel_booking(self):

        selected = self.tree.selection()

        if not selected:

            self.show_message(
                "Select Booking",
                "Please select a booking first.",
                "#D97706"
            )

            return

        booking_id = self.tree.item(
            selected[0],
            "values"
        )[0]

        try:

            booking = run_query(
                """
                SELECT status
                FROM bookings
                WHERE id = %s
                AND customer_id = %s
                """,
                (
                    booking_id,
                    self.user["id"]
                ),
                fetch=True,
                one=True
            )

            if not booking:

                self.show_message(
                    "Booking Not Found",
                    "This booking could not be found.",
                    "#DC2626"
                )

                return

            if booking["status"] != "pending":

                self.show_message(
                    "Cannot Cancel",
                    "Only pending bookings can be cancelled.\n\n"
                    "Current status: "
                    + booking["status"].capitalize(),
                    "#D97706"
                )

                return

            confirm = self.ask_confirmation(
                "Cancel Booking",
                "Are you sure you want to cancel booking #"
                + str(booking_id) + "?"
            )

            if not confirm:
                return

            run_query(
                """
                UPDATE bookings
                SET status = 'cancelled'
                WHERE id = %s
                AND customer_id = %s
                AND status = 'pending'
                """,
                (
                    booking_id,
                    self.user["id"]
                )
            )

            refunded = refund_booking(booking_id)

            message = "Your booking has been cancelled successfully."

            if refunded:
                message += "\n\nYour payment has been refunded."

            self.show_message(
                "Booking Cancelled",
                message,
                "#16A34A"
            )

            self.refresh_bookings()

        except Exception as error:

            self.show_message(
                "Cancellation Error",
                str(error),
                "#DC2626"
            )

    def logout(self):

        self.clear_screen()

        from main import RideNowApp

        RideNowApp(self.root)
