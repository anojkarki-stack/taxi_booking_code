
import tkinter as tk
from tkinter import ttk

from database import run_query
from ui import money
from payment import payment_text, mark_cash_paid, refund_booking


class DriverDashboard:

    def __init__(self, root, user):

        self.root = root
        self.user = user

        self.show_dashboard()

    # -------------------------------
    # CUSTOM POPUP
    # -------------------------------
    def show_message(self, title, message, color="#2563EB"):

        popup = tk.Toplevel(self.root)
        popup.title(title)
        popup.geometry("420x230")
        popup.configure(bg="white")
        popup.transient(self.root)
        popup.grab_set()
        popup.resizable(False, False)

        tk.Label(
            popup,
            text=title,
            font=("Segoe UI", 17, "bold"),
            fg=color,
            bg="white"
        ).pack(pady=(25, 12))

        tk.Label(
            popup,
            text=message,
            font=("Segoe UI", 10),
            fg="#14213D",
            bg="white",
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
            relief="flat",
            width=14,
            pady=7
        ).pack(pady=12)

    # -------------------------------
    # CONFIRMATION POPUP
    # -------------------------------
    def ask_confirmation(self, title, message):

        result = {"answer": False}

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
            font=("Segoe UI", 17, "bold"),
            fg="#14213D",
            bg="white"
        ).pack(pady=(25, 12))

        tk.Label(
            popup,
            text=message,
            font=("Segoe UI", 10),
            fg="#14213D",
            bg="white",
            wraplength=360
        ).pack(padx=15, pady=10)

        buttons = tk.Frame(popup, bg="white")
        buttons.pack(pady=12)

        def confirm():

            result["answer"] = True
            popup.destroy()

        tk.Button(
            buttons,
            text="Yes",
            command=confirm,
            bg="#16A34A",
            fg="white",
            width=12,
            relief="flat",
            pady=7
        ).pack(side="left", padx=8)

        tk.Button(
            buttons,
            text="Cancel",
            command=popup.destroy,
            bg="#DC2626",
            fg="white",
            width=12,
            relief="flat",
            pady=7
        ).pack(side="left", padx=8)

        self.root.wait_window(popup)

        return result["answer"]

    # -------------------------------
    # CLEAR SCREEN
    # -------------------------------
    def clear_screen(self):

        for widget in self.root.winfo_children():
            widget.destroy()

    # -------------------------------
    # DRIVER DASHBOARD
    # -------------------------------
    def show_dashboard(self):

        self.clear_screen()

        self.root.title("RideNow - Driver Dashboard")
        self.root.geometry("1200x700")
        self.root.configure(bg="#F3F6FB")

        main = tk.Frame(
            self.root,
            bg="#F3F6FB"
        )
        main.pack(fill="both", expand=True)

        # HEADER
        header = tk.Frame(
            main,
            bg="#14213D",
            height=120
        )
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text="RideNow Driver Dashboard",
            font=("Segoe UI", 24, "bold"),
            fg="#FFFFFF",
            bg="#14213D"
        ).pack(pady=(18, 5))

        tk.Label(
            header,
            text=f"Welcome, {self.user['full_name']}",
            font=("Segoe UI", 12),
            fg="#DBEAFE",
            bg="#14213D"
        ).pack()

        # BUTTONS
        buttons = tk.Frame(
            main,
            bg="#F3F6FB"
        )
        buttons.pack(pady=18)

        button_style = {
            "font": ("Segoe UI", 9, "bold"),
            "fg": "white",
            "relief": "flat",
            "cursor": "hand2",
            "width": 13,
            "pady": 10
        }

        tk.Button(
            buttons,
            text="Accept Ride",
            bg="#16A34A",
            command=self.accept_ride,
            **button_style
        ).grid(row=0, column=0, padx=4)

        tk.Button(
            buttons,
            text="Reject Ride",
            bg="#DC2626",
            command=self.reject_ride,
            **button_style
        ).grid(row=0, column=1, padx=4)

        tk.Button(
            buttons,
            text="Start Ride",
            bg="#2563EB",
            command=self.start_ride,
            **button_style
        ).grid(row=0, column=2, padx=4)

        tk.Button(
            buttons,
            text="Complete Ride",
            bg="#0F766E",
            command=self.complete_ride,
            **button_style
        ).grid(row=0, column=3, padx=4)

        tk.Button(
            buttons,
            text="Ride Details",
            bg="#475569",
            command=self.view_details,
            **button_style
        ).grid(row=0, column=4, padx=4)

        tk.Button(
            buttons,
            text="Refresh",
            bg="#64748B",
            command=self.refresh_bookings,
            **button_style
        ).grid(row=0, column=5, padx=4)

        tk.Button(
            buttons,
            text="Logout",
            bg="#14213D",
            command=self.logout,
            **button_style
        ).grid(row=0, column=6, padx=4)

        # TABLE
        table_frame = tk.Frame(
            main,
            bg="white"
        )
        table_frame.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=(5, 20)
        )

        columns = (
            "id",
            "customer",
            "pickup",
            "destination",
            "vehicle",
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
            "customer": "Customer",
            "pickup": "Pickup",
            "destination": "Destination",
            "vehicle": "Vehicle",
            "fare": "Fare (NPR)",
            "payment": "Payment",
            "status": "Status"
        }

        widths = {
            "id": 80,
            "customer": 150,
            "pickup": 180,
            "destination": 180,
            "vehicle": 100,
            "fare": 110,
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

        self.refresh_bookings()

    # -------------------------------
    # REFRESH BOOKINGS
    # -------------------------------
    def refresh_bookings(self):

        for item in self.tree.get_children():
            self.tree.delete(item)

        try:

            bookings = run_query(
                """
                SELECT
                    b.id,
                    u.full_name AS customer,
                    b.pickup,
                    b.destination,
                    b.vehicle_type,
                    b.fare,
                    b.payment_method,
                    b.payment_status,
                    b.status
                FROM bookings b
                JOIN users u
                    ON b.customer_id = u.id
                WHERE
                    (
                        b.status = 'pending'
                        AND b.driver_id IS NULL
                    )
                    OR b.driver_id = %s
                ORDER BY b.id DESC
                """,
                (self.user["id"],),
                fetch=True
            )

            for booking in bookings:

                self.tree.insert(
                    "",
                    "end",
                    values=(
                        booking["id"],
                        booking["customer"],
                        booking["pickup"],
                        booking["destination"],
                        booking["vehicle_type"],
                        money(booking["fare"]),
                        payment_text(
                            booking["payment_method"],
                            booking["payment_status"]
                        ),
                        booking["status"]
                    )
                )

        except Exception as error:

            self.show_message(
                "Database Error",
                str(error),
                "#DC2626"
            )

    # -------------------------------
    # GET SELECTED BOOKING
    # -------------------------------
    def get_selected_booking(self):

        selected = self.tree.selection()

        if not selected:

            self.show_message(
                "Select Booking",
                "Please select a booking first.",
                "#D97706"
            )

            return None

        values = self.tree.item(
            selected[0],
            "values"
        )

        return values[0]

    # -------------------------------
    # ACCEPT RIDE
    # -------------------------------
    def accept_ride(self):

        booking_id = self.get_selected_booking()

        if booking_id is None:
            return

        try:

            run_query(
                """
                UPDATE bookings
                SET driver_id = %s,
                    status = 'accepted'
                WHERE id = %s
                  AND status = 'pending'
                  AND driver_id IS NULL
                """,
                (self.user["id"], booking_id)
            )

            booking = run_query(
                """
                SELECT status, driver_id
                FROM bookings
                WHERE id = %s
                """,
                (booking_id,),
                fetch=True,
                one=True
            )

            if (
                booking
                and str(booking["driver_id"]) == str(self.user["id"])
                and booking["status"] == "accepted"
            ):

                self.show_message(
                    "Ride Accepted",
                    "You have successfully accepted this ride.",
                    "#16A34A"
                )

            else:

                self.show_message(
                    "Ride Unavailable",
                    "Another driver may have accepted this ride.",
                    "#D97706"
                )

            self.refresh_bookings()

        except Exception as error:

            self.show_message(
                "Error",
                str(error),
                "#DC2626"
            )

    # -------------------------------
    # REJECT RIDE
    # -------------------------------
    def reject_ride(self):

        booking_id = self.get_selected_booking()

        if booking_id is None:
            return

        if not self.ask_confirmation(
            "Reject Ride",
            "Are you sure you want to reject this ride?"
        ):
            return

        try:

            run_query(
                """
                UPDATE bookings
                SET status = 'rejected'
                WHERE id = %s
                  AND status = 'pending'
                  AND driver_id IS NULL
                """,
                (booking_id,)
            )

            refund_booking(booking_id)

            self.show_message(
                "RideNow",
                "Ride rejection request processed.",
                "#16A34A"
            )

            self.refresh_bookings()

        except Exception as error:

            self.show_message(
                "Error",
                str(error),
                "#DC2626"
            )

    # -------------------------------
    # START RIDE
    # -------------------------------
    def start_ride(self):

        booking_id = self.get_selected_booking()

        if booking_id is None:
            return

        try:

            run_query(
                """
                UPDATE bookings
                SET status = 'ongoing'
                WHERE id = %s
                  AND driver_id = %s
                  AND status = 'accepted'
                """,
                (booking_id, self.user["id"])
            )

            booking = run_query(
                """
                SELECT status
                FROM bookings
                WHERE id = %s
                  AND driver_id = %s
                """,
                (booking_id, self.user["id"]),
                fetch=True,
                one=True
            )

            if booking and booking["status"] == "ongoing":

                self.show_message(
                    "Ride Started",
                    "Your ride has started successfully.",
                    "#16A34A"
                )

            else:

                self.show_message(
                    "Cannot Start",
                    "This ride is not available to start.",
                    "#D97706"
                )

            self.refresh_bookings()

        except Exception as error:

            self.show_message(
                "Error",
                str(error),
                "#DC2626"
            )

    # -------------------------------
    # COMPLETE RIDE
    # -------------------------------
    def complete_ride(self):

        booking_id = self.get_selected_booking()

        if booking_id is None:
            return

        if not self.ask_confirmation(
            "Complete Ride",
            "Are you sure you have completed this ride?"
        ):
            return

        try:

            run_query(
                """
                UPDATE bookings
                SET status = 'completed'
                WHERE id = %s
                  AND driver_id = %s
                  AND status = 'ongoing'
                """,
                (booking_id, self.user["id"])
            )

            booking = run_query(
                """
                SELECT status
                FROM bookings
                WHERE id = %s
                  AND driver_id = %s
                """,
                (booking_id, self.user["id"]),
                fetch=True,
                one=True
            )

            if booking and booking["status"] == "completed":

                collected = mark_cash_paid(booking_id)

                message = "Ride completed successfully."

                if collected:
                    message += "\n\nCash payment collected."

                self.show_message(
                    "Ride Completed",
                    message,
                    "#16A34A"
                )

            else:

                self.show_message(
                    "Cannot Complete",
                    "Start the ride before completing it.",
                    "#D97706"
                )

            self.refresh_bookings()

        except Exception as error:

            self.show_message(
                "Error",
                str(error),
                "#DC2626"
            )

    # -------------------------------
    # RIDE DETAILS
    # -------------------------------
    def view_details(self):

        booking_id = self.get_selected_booking()

        if booking_id is None:
            return

        try:

            booking = run_query(
                """
                SELECT *
                FROM bookings
                WHERE id = %s
                  AND (
                      driver_id = %s
                      OR (
                          status = 'pending'
                          AND driver_id IS NULL
                      )
                  )
                """,
                (booking_id, self.user["id"]),
                fetch=True,
                one=True
            )

            if not booking:

                self.show_message(
                    "Error",
                    "Booking not found or no longer available.",
                    "#DC2626"
                )

                return

            self.show_message(
                "Ride #" + str(booking["id"]),
                "Pickup: " + booking["pickup"] + "\n"
                "Destination: " + booking["destination"] + "\n"
                "Ride date: " + str(booking["ride_date"]) + "\n"
                "Passengers: " + str(booking["passengers"]) + "\n"
                "Fare: " + money(booking["fare"]) + "\n"
                "Payment: " + payment_text(
                    booking["payment_method"],
                    booking["payment_status"]
                )
            )

        except Exception as error:

            self.show_message(
                "Error",
                str(error),
                "#DC2626"
            )

    # -------------------------------
    # LOGOUT
    # -------------------------------
    def logout(self):

        if not self.ask_confirmation(
            "Logout",
            "Are you sure you want to logout?"
        ):
            return

        self.clear_screen()

        from main import RideNowApp

        RideNowApp(self.root)
