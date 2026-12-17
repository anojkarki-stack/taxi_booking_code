
import tkinter as tk
from tkinter import ttk
from datetime import datetime, timedelta

from database import run_query
from places import PlaceSearchEntry
from payment import PAYMENT_METHODS, process_payment, record_payment
from ui import BG, WHITE, NAVY, BLUE, GREY, GREEN, LIGHT_BLUE, money


class BookingWindow:

    def __init__(self, parent, user, refresh):

        self.user = user
        self.refresh = refresh

        self.fares = {
            "Mini": 350,
            "Sedan": 500,
            "SUV": 750
        }

        self.win = tk.Toplevel(parent)
        self.win.title("RideNow - Book Your Taxi")
        self.win.geometry("720x860")
        self.win.minsize(600, 600)
        self.win.configure(bg=BG)

        self.win.protocol("WM_DELETE_WINDOW", self.close_window)

        self.build_interface()

    # -------------------------------
    # CLOSE WINDOW
    # -------------------------------
    def close_window(self):

        try:
            self.canvas.unbind_all("<MouseWheel>")
        except tk.TclError:
            pass

        self.win.destroy()

    # -------------------------------
    # CUSTOM POPUP
    # -------------------------------
    def show_message(self, title, message, color=BLUE):

        popup = tk.Toplevel(self.win)
        popup.title(title)
        popup.geometry("420x300")
        popup.configure(bg=WHITE)
        popup.transient(self.win)
        popup.grab_set()
        popup.resizable(False, False)

        tk.Label(
            popup,
            text=title,
            font=("Segoe UI", 17, "bold"),
            fg=color,
            bg=WHITE
        ).pack(pady=(25, 12))

        tk.Label(
            popup,
            text=message,
            font=("Segoe UI", 10),
            fg=NAVY,
            bg=WHITE,
            wraplength=370,
            justify="center"
        ).pack(padx=15, pady=10)

        tk.Button(
            popup,
            text="OK",
            command=popup.destroy,
            bg=BLUE,
            fg=WHITE,
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            width=14,
            pady=7
        ).pack(pady=12)

        self.win.wait_window(popup)

    # -------------------------------
    # BUILD BOOKING FORM
    # -------------------------------
    def build_interface(self):

        header = tk.Frame(
            self.win,
            bg=NAVY,
            height=100
        )
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text="RideNow",
            font=("Segoe UI", 24, "bold"),
            bg=NAVY,
            fg=WHITE
        ).pack(pady=(13, 2))

        tk.Label(
            header,
            text="Book your next ride across Nepal",
            font=("Segoe UI", 10),
            bg=NAVY,
            fg="#DCE8FF"
        ).pack()

        # SCROLLABLE FORM AREA
        container = tk.Frame(self.win, bg=BG)
        container.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=10
        )

        self.canvas = tk.Canvas(
            container,
            bg=BG,
            highlightthickness=0
        )

        scrollbar = ttk.Scrollbar(
            container,
            orient="vertical",
            command=self.canvas.yview
        )

        self.canvas.configure(
            yscrollcommand=scrollbar.set
        )

        scrollbar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)

        self.content = tk.Frame(
            self.canvas,
            bg=BG
        )

        self.canvas_window = self.canvas.create_window(
            (0, 0),
            window=self.content,
            anchor="nw"
        )

        self.content.bind(
            "<Configure>",
            self.update_scroll_region
        )

        self.canvas.bind(
            "<Configure>",
            self.resize_content
        )

        self.canvas.bind_all(
            "<MouseWheel>",
            self.mouse_scroll
        )

        self.create_form_fields()

        # FIXED BOOKING BUTTON
        footer = tk.Frame(
            self.win,
            bg=WHITE,
            highlightbackground="#DCE3EE",
            highlightthickness=1
        )
        footer.pack(fill="x", side="bottom")

        tk.Button(
            footer,
            text="CONFIRM TAXI BOOKING",
            command=self.book,
            bg=GREEN,
            fg=WHITE,
            activebackground="#128354",
            activeforeground=WHITE,
            font=("Segoe UI", 12, "bold"),
            relief="flat",
            cursor="hand2",
            pady=14
        ).pack(fill="x", padx=20, pady=12)

    # -------------------------------
    # SCROLL FUNCTIONS
    # -------------------------------
    def update_scroll_region(self, event=None):

        self.canvas.configure(
            scrollregion=self.canvas.bbox("all")
        )

    def resize_content(self, event):

        self.canvas.itemconfigure(
            self.canvas_window,
            width=event.width
        )

    def mouse_scroll(self, event):

        if self.canvas.winfo_exists():
            self.canvas.yview_scroll(
                int(-1 * (event.delta / 120)),
                "units"
            )

    # -------------------------------
    # CREATE FORM FIELDS
    # -------------------------------
    def create_form_fields(self):

        content = self.content

        tk.Label(
            content,
            text="Book Your Taxi",
            font=("Segoe UI", 20, "bold"),
            bg=BG,
            fg=NAVY
        ).pack(anchor="w", pady=(8, 15))

        # PICKUP
        self.pickup = self.create_place_field(
            content,
            "Pickup Location"
        )

        # DESTINATION
        self.destination = self.create_place_field(
            content,
            "Destination"
        )

        tk.Label(
            content,
            text="Type a place name and pick a suggestion, "
                 "or type any address.",
            bg=BG,
            fg=GREY,
            font=("Segoe UI", 9)
        ).pack(anchor="w", pady=(0, 8))

        # DATE AND TIME
        date_time = tk.Frame(content, bg=BG)
        date_time.pack(fill="x", pady=8)

        date_frame = tk.Frame(date_time, bg=BG)
        date_frame.pack(
            side="left",
            fill="x",
            expand=True,
            padx=(0, 8)
        )

        time_frame = tk.Frame(date_time, bg=BG)
        time_frame.pack(
            side="left",
            fill="x",
            expand=True,
            padx=(8, 0)
        )

        tk.Label(
            date_frame,
            text="Ride Date (YYYY-MM-DD)",
            bg=BG,
            fg=NAVY,
            font=("Segoe UI", 10, "bold")
        ).pack(anchor="w")

        self.date = ttk.Entry(date_frame)
        self.date.pack(fill="x", pady=6)

        self.date.insert(
            0,
            datetime.now().strftime("%Y-%m-%d")
        )

        tk.Label(
            time_frame,
            text="Ride Time (HH:MM)",
            bg=BG,
            fg=NAVY,
            font=("Segoe UI", 10, "bold")
        ).pack(anchor="w")

        self.time = ttk.Entry(time_frame)
        self.time.pack(fill="x", pady=6)

        self.time.insert(
            0,
            (datetime.now() + timedelta(hours=1)).strftime("%H:%M")
        )

        # VEHICLE
        tk.Label(
            content,
            text="Choose Your Vehicle",
            font=("Segoe UI", 12, "bold"),
            bg=BG,
            fg=NAVY
        ).pack(anchor="w", pady=(12, 5))

        self.vehicle = ttk.Combobox(
            content,
            values=["Mini", "Sedan", "SUV"],
            state="readonly"
        )

        self.vehicle.set("Mini")
        self.vehicle.pack(fill="x", pady=5)

        self.vehicle.bind(
            "<<ComboboxSelected>>",
            self.update_fare
        )

        # PASSENGERS
        tk.Label(
            content,
            text="Number of Passengers",
            bg=BG,
            fg=NAVY,
            font=("Segoe UI", 10, "bold")
        ).pack(anchor="w", pady=(12, 5))

        self.passengers = ttk.Spinbox(
            content,
            from_=1,
            to=6
        )

        self.passengers.set("1")
        self.passengers.pack(fill="x", pady=5)

        # PAYMENT METHOD
        tk.Label(
            content,
            text="Payment Method",
            bg=BG,
            fg=NAVY,
            font=("Segoe UI", 10, "bold")
        ).pack(anchor="w", pady=(12, 5))

        self.payment = ttk.Combobox(
            content,
            values=PAYMENT_METHODS,
            state="readonly"
        )

        self.payment.set("Cash")
        self.payment.pack(fill="x", pady=5)

        self.payment.bind(
            "<<ComboboxSelected>>",
            self.update_payment_note
        )

        self.payment_note = tk.Label(
            content,
            text="Pay the driver in cash at the end of the ride.",
            bg=BG,
            fg=GREY,
            font=("Segoe UI", 9)
        )

        self.payment_note.pack(anchor="w")

        # FARE DISPLAY
        fare_card = tk.Frame(
            content,
            bg=LIGHT_BLUE,
            highlightbackground="#C9DBFA",
            highlightthickness=1
        )

        fare_card.pack(fill="x", pady=18)

        tk.Label(
            fare_card,
            text="Estimated Taxi Fare",
            bg=LIGHT_BLUE,
            fg=NAVY,
            font=("Segoe UI", 11)
        ).pack(pady=(12, 2))

        self.fare_label = tk.Label(
            fare_card,
            text=money(350),
            bg=LIGHT_BLUE,
            fg=BLUE,
            font=("Segoe UI", 23, "bold")
        )

        self.fare_label.pack(pady=(0, 12))

        tk.Label(
            content,
            text="Please check your locations and ride details before booking.",
            bg=BG,
            fg=GREY,
            font=("Segoe UI", 9)
        ).pack(pady=(5, 20))

    # -------------------------------
    # CREATE INPUT FIELD
    # -------------------------------
    def create_field(self, parent, label):

        tk.Label(
            parent,
            text=label,
            bg=BG,
            fg=NAVY,
            font=("Segoe UI", 10, "bold")
        ).pack(anchor="w", pady=(5, 3))

        entry = ttk.Entry(parent)
        entry.pack(fill="x", pady=(0, 10))

        return entry

    def create_place_field(self, parent, label):

        tk.Label(
            parent,
            text=label,
            bg=BG,
            fg=NAVY,
            font=("Segoe UI", 10, "bold")
        ).pack(anchor="w", pady=(5, 3))

        field = PlaceSearchEntry(parent, bg=BG)
        field.pack(fill="x", pady=(0, 10))

        return field

    def update_payment_note(self, event=None):

        if self.payment.get() == "Cash":
            note = "Pay the driver in cash at the end of the ride."
        else:
            note = "You will pay now. Refunded if the booking is cancelled."

        self.payment_note.config(text=note)

    # -------------------------------
    # UPDATE FARE
    # -------------------------------
    def update_fare(self, event=None):

        fare = self.fares.get(
            self.vehicle.get(),
            350
        )

        self.fare_label.config(
            text=money(fare)
        )

    # -------------------------------
    # BOOK TAXI
    # -------------------------------
    def book(self):

        pickup = self.pickup.get().strip()
        destination = self.destination.get().strip()

        # CHECK LOCATIONS
        if not pickup or not destination:

            self.show_message(
                "Missing Details",
                "Please enter pickup and destination.",
                "#DC2626"
            )
            return

        if pickup.lower() == destination.lower():

            self.show_message(
                "Invalid Locations",
                "Pickup and destination must be different.",
                "#DC2626"
            )
            return

        # CHECK DATE AND TIME
        try:

            ride_date = datetime.strptime(
                self.date.get().strip() + " " +
                self.time.get().strip(),
                "%Y-%m-%d %H:%M"
            )

            if ride_date < datetime.now():

                raise ValueError(
                    "Please choose a future date and time."
                )

            passengers = int(
                self.passengers.get()
            )

            if not 1 <= passengers <= 6:

                raise ValueError(
                    "Passengers must be between 1 and 6."
                )

        except ValueError as error:

            self.show_message(
                "Invalid Details",
                str(error),
                "#DC2626"
            )
            return

        # CHECK VEHICLE
        vehicle = self.vehicle.get()
        fare = self.fares.get(vehicle)

        if fare is None:

            self.show_message(
                "Vehicle Error",
                "Please select a vehicle.",
                "#DC2626"
            )
            return

        # PAYMENT
        method = self.payment.get()

        paid, reference = process_payment(
            self.win,
            method,
            fare
        )

        if not paid:

            self.show_message(
                "Payment Cancelled",
                "No booking was made because the payment "
                "was not completed.",
                "#D97706"
            )
            return

        payment_status = "unpaid" if method == "Cash" else "paid"

        # SAVE BOOKING TO MYSQL
        try:

            booking_id = run_query(
                """
                INSERT INTO bookings (
                    customer_id,
                    pickup,
                    destination,
                    ride_date,
                    vehicle_type,
                    passengers,
                    fare,
                    status,
                    payment_method,
                    payment_status
                )
                VALUES (
                    %s, %s, %s, %s, %s, %s, %s,
                    'pending', %s, %s
                )
                """,
                (
                    self.user["id"],
                    pickup,
                    destination,
                    ride_date,
                    vehicle,
                    passengers,
                    fare,
                    method,
                    payment_status
                )
            )

            if method != "Cash":

                record_payment(
                    booking_id,
                    self.user["id"],
                    method,
                    fare,
                    "paid",
                    reference
                )

            if method == "Cash":
                payment_line = "Payment: Cash to driver"
            else:
                payment_line = (
                    f"Payment: {method} - PAID\n"
                    f"Reference: {reference}"
                )

            self.show_message(
                "Booking Successful",
                "Your taxi has been booked!\n\n"
                f"Pickup: {pickup}\n"
                f"Destination: {destination}\n"
                f"Vehicle: {vehicle}\n"
                f"Passengers: {passengers}\n"
                f"Total Fare: {money(fare)}\n"
                f"{payment_line}\n\n"
                "Your booking is waiting for a driver.",
                GREEN
            )

            self.refresh()
            self.close_window()

        except Exception as error:

            self.show_message(
                "Booking Error",
                str(error),
                "#DC2626"
            )
