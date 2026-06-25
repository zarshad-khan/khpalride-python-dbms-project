"""
app.py - KhpalRide Main Application
=====================================
FIX LOG:
--------
- Fixed IndentationError: self.current_user and self.balance_label now correctly
  placed inside __init__ body.
- Removed stray 'self.' lines outside any method scope.
- All async wrappers correctly pass arguments to db functions.
- offer_a_ride now passes fare parameter (was missing).
"""



import threading
from datetime import datetime
from tkinter import messagebox

import customtkinter as ctk

import db_operations as db
from config import APP_TITLE, APP_WIDTH, APP_HEIGHT, THEME, COLOR_THEME

# ── Global appearance ────────────────────────────────────────────────────────
ctk.set_appearance_mode(THEME)
ctk.set_default_color_theme(COLOR_THEME)

# ── Colour palette ───────────────────────────────────────────────────────────
CLR_SIDEBAR    = "#16213e"
CLR_CARD       = "#1a1a2e"
CLR_ACCENT     = "#0f3460"
CLR_PRIMARY    = "#3b82f6"
CLR_SUCCESS    = "#10b981"
CLR_WARNING    = "#f59e0b"
CLR_DANGER     = "#ef4444"
CLR_TEXT_MUTED = "#94a3b8"
CLR_BG         = "#0f172a"


# ─────────────────────────────────────────────────────────────────────────────
# UTILITY HELPERS
# ─────────────────────────────────────────────────────────────────────────────

def labeled_entry(parent, label_text: str, placeholder: str = "",
                  show: str = "", width: int = 360) -> ctk.CTkEntry:
    """Render a small label then return a CTkEntry below it."""
    ctk.CTkLabel(
        parent, text=label_text,
        font=ctk.CTkFont(size=11),
        text_color=CLR_TEXT_MUTED, anchor="w"
    ).pack(fill="x", padx=2)
    entry = ctk.CTkEntry(
        parent, width=width, height=40,
        placeholder_text=placeholder, show=show
    )
    entry.pack(pady=(2, 8))
    return entry


def section_title(parent, text: str):
    ctk.CTkLabel(
        parent, text=text,
        font=ctk.CTkFont(size=22, weight="bold")
    ).pack(anchor="w", pady=(0, 16))


def status_badge(text: str) -> str:
    return {
        "Confirmed": "✅ Confirmed",
        "Pending":   "⏳ Pending",
        "Cancelled": "❌ Cancelled",
        "Scheduled": "🗓 Scheduled",
        "Ongoing":   "🚗 Ongoing",
        "Completed": "✔️ Completed",
    }.get(text, text)


# ─────────────────────────────────────────────────────────────────────────────
# MAIN APPLICATION
# ─────────────────────────────────────────────────────────────────────────────

class KhpalRideApp(ctk.CTk):

    def __init__(self):
        super().__init__()
        self.title(APP_TITLE)
        self.geometry(f"{APP_WIDTH}x{APP_HEIGHT}")
        self.resizable(True, True)
        self.minsize(900, 600)
        self.configure(fg_color=CLR_BG)

        # FIX: these must be inside __init__, not floating at class scope
        self.current_user: dict | None = None
        self.balance_label: ctk.CTkLabel | None = None

        self.container = ctk.CTkFrame(self, fg_color="transparent")
        self.container.pack(fill="both", expand=True)

        self.show_login()

    # ── Internals ─────────────────────────────────────────────────────────────

    def _clear(self):
        for w in self.container.winfo_children():
            w.destroy()

    def _run_async(self, fn, *args, on_done=None):
        def worker():
            result = fn(*args)
            if on_done:
                self.after(0, lambda: on_done(result))
        threading.Thread(target=worker, daemon=True).start()

    def _set_size(self, w: int, h: int):
        self.geometry(f"{w}x{h}")

    def _update_wallet_ui(self):
        """Instantly refresh the wallet balance shown in the sidebar."""
        if self.balance_label and self.current_user:
            if self.current_user["balance"] > 0:
                self.balance_label.configure(
                    text=f"💳   PKR {self.current_user['balance']:,.2f}"
                )
            else:
                self.balance_label.configure(text="💳   PKR 0.00")

    # ─────────────────────────────────────────────────────────────────────────
    # SCREEN: LOGIN
    # ─────────────────────────────────────────────────────────────────────────

    def show_login(self):
        self._clear()
        self.current_user = None
        self._set_size(APP_WIDTH, APP_HEIGHT)

        # Left branding panel
        left = ctk.CTkFrame(self.container, width=400,
                            corner_radius=0, fg_color=CLR_SIDEBAR)
        left.pack(side="left", fill="both")
        left.pack_propagate(False)

        ctk.CTkLabel(
            left, text="KhpalRide",
            font=ctk.CTkFont(family="Helvetica", size=42, weight="bold"),
            text_color=CLR_PRIMARY
        ).place(relx=0.5, rely=0.38, anchor="center")

        ctk.CTkLabel(
            left, text="Smart Carpooling for Pakistan 🇵🇰",
            font=ctk.CTkFont(size=13), text_color=CLR_TEXT_MUTED
        ).place(relx=0.5, rely=0.47, anchor="center")

        ctk.CTkLabel(
            left, text="Islamabad  ·  Rawalpindi",
            font=ctk.CTkFont(size=11), text_color="#475569"
        ).place(relx=0.5, rely=0.54, anchor="center")

        # Right login form
        right = ctk.CTkFrame(self.container, corner_radius=0, fg_color="transparent")
        right.pack(side="right", fill="both", expand=True)

        form = ctk.CTkFrame(right, fg_color="transparent")
        form.place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(form, text="Sign In",
                     font=ctk.CTkFont(size=28, weight="bold")).pack(pady=(0, 4))
        ctk.CTkLabel(form, text="Welcome back to KhpalRide",
                     font=ctk.CTkFont(size=13),
                     text_color=CLR_TEXT_MUTED).pack(pady=(0, 20))

        self._login_email = labeled_entry(form, "Email Address", "you@example.com")
        self._login_pass  = labeled_entry(form, "Password", "••••••••", show="*")

        ctk.CTkLabel(
            form, text="Select Login Mode",
            font=ctk.CTkFont(size=11),
            text_color=CLR_TEXT_MUTED, anchor="w"
        ).pack(fill="x", padx=2)

        self._login_role_var = ctk.StringVar(value="Passenger")
        ctk.CTkSegmentedButton(
            form, width=360, height=38,
            values=["Passenger", "Driver"],
            variable=self._login_role_var,
            selected_color=CLR_PRIMARY,
            selected_hover_color="#2563eb"
        ).pack(pady=(2, 16))

        self._btn_login = ctk.CTkButton(
            form, width=360, height=44, text="Sign In",
            fg_color=CLR_PRIMARY, hover_color="#2563eb",
            command=self._on_login
        )
        self._btn_login.pack(pady=(4, 12))

        ctk.CTkButton(
            form, text="Don't have an account? Create one →",
            fg_color="transparent", hover=False,
            text_color=CLR_PRIMARY, command=self.show_register
        ).pack()

        self.bind("<Return>", lambda _: self._on_login())

    def _on_login(self):
        email = self._login_email.get().strip()
        pwd   = self._login_pass.get().strip()
        role  = self._login_role_var.get()

        if not email or not pwd:
            messagebox.showwarning("Missing Fields",
                                   "Please enter both your email and password.")
            return

        self._btn_login.configure(state="disabled", text="Signing in…")

        def done(result):
            user, msg = result
            self._btn_login.configure(state="normal", text="Sign In")
            if user:
                self.current_user = user
                self.show_dashboard()
            else:
                messagebox.showerror("Sign In Failed", msg)

        self._run_async(db.authenticate_user, email, pwd, role, on_done=done)

    # ─────────────────────────────────────────────────────────────────────────
    # SCREEN: REGISTER
    # ─────────────────────────────────────────────────────────────────────────

    def show_register(self):
        self._clear()
        self.unbind("<Return>")
        self._set_size(700, 780)

        outer = ctk.CTkFrame(self.container, fg_color=CLR_BG)
        outer.pack(fill="both", expand=True)

        scroll = ctk.CTkScrollableFrame(outer, fg_color=CLR_CARD,
                                        corner_radius=16, width=500)
        scroll.place(relx=0.5, rely=0.5, anchor="center")

        inner = ctk.CTkFrame(scroll, fg_color="transparent")
        inner.pack(padx=36, pady=28, fill="x")

        ctk.CTkLabel(inner, text="Create Account",
                     font=ctk.CTkFont(size=26, weight="bold")).pack(pady=(0, 4))
        ctk.CTkLabel(inner, text="Join the KhpalRide network today",
                     font=ctk.CTkFont(size=12),
                     text_color=CLR_TEXT_MUTED).pack(pady=(0, 20))

        self._reg_name  = labeled_entry(inner, "Full Name",
                                        "e.g. Zarshad Khan", width=400)
        self._reg_email = labeled_entry(inner, "Email Address",
                                        "you@example.com", width=400)
        self._reg_phone = labeled_entry(inner, "Phone Number",
                                        "03XXXXXXXXX", width=400)
        self._reg_pass  = labeled_entry(inner, "Password (min 6 characters)",
                                        "Create a strong password",
                                        show="*", width=400)

        ctk.CTkLabel(
            inner, text="Select Account Type",
            font=ctk.CTkFont(size=11),
            text_color=CLR_TEXT_MUTED, anchor="w"
        ).pack(fill="x", padx=2)

        self._reg_role_var = ctk.StringVar(value="Passenger")
        ctk.CTkSegmentedButton(
            inner, width=400, height=38,
            values=["Passenger", "Driver"],
            variable=self._reg_role_var,
            selected_color=CLR_SUCCESS,
            selected_hover_color="#059669"
        ).pack(pady=(2, 20))

        self._btn_reg = ctk.CTkButton(
            inner, width=400, height=44, text="Create Account",
            fg_color=CLR_SUCCESS, hover_color="#059669",
            command=self._on_register
        )
        self._btn_reg.pack(pady=(10, 12))

        ctk.CTkButton(
            inner, text="Already have an account? Sign In →",
            fg_color="transparent", hover=False,
            text_color=CLR_PRIMARY, command=self.show_login
        ).pack(pady=(0, 8))

    def _on_register(self):
        name  = self._reg_name.get().strip()
        email = self._reg_email.get().strip()
        phone = self._reg_phone.get().strip()
        pwd   = self._reg_pass.get().strip()
        role  = self._reg_role_var.get()

        if not name or not email or not phone or not pwd:
            messagebox.showwarning("Missing Fields", "Please complete all fields.")
            return

        if len(pwd) < 6:
            messagebox.showwarning("Weak Password",
                                   "Password must be at least 6 characters.")
            return

        self._btn_reg.configure(state="disabled", text="Creating account…")

        def done(result):
            success, msg = result
            self._btn_reg.configure(state="normal", text="Create Account")
            if success:
                messagebox.showinfo("Account Created ✅", msg)
                self.show_login()
            else:
                messagebox.showerror("Registration Failed", msg)

        self._run_async(db.register_user, name, email, phone, pwd, role, on_done=done)

    # ─────────────────────────────────────────────────────────────────────────
    # SCREEN: DASHBOARD
    # ─────────────────────────────────────────────────────────────────────────

    def show_dashboard(self):
        self._clear()
        self.unbind("<Return>")
        self._set_size(APP_WIDTH, APP_HEIGHT)

        user = self.current_user

        # ── Sidebar ───────────────────────────────────────────────────────
        sidebar = ctk.CTkFrame(self.container, width=220,
                               corner_radius=0, fg_color=CLR_SIDEBAR)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        ctk.CTkLabel(sidebar, text="KhpalRide",
                     font=ctk.CTkFont(size=20, weight="bold"),
                     text_color=CLR_PRIMARY).pack(pady=(28, 2), padx=20, anchor="w")
        ctk.CTkLabel(sidebar, text="Smart Carpooling",
                     font=ctk.CTkFont(size=10),
                     text_color="#475569").pack(padx=20, anchor="w")

        # User card
        ucard = ctk.CTkFrame(sidebar, fg_color=CLR_ACCENT, corner_radius=10)
        ucard.pack(fill="x", padx=14, pady=16)

        ctk.CTkLabel(ucard, text=f"👤   {user['name']}",
                     font=ctk.CTkFont(size=12, weight="bold"),
                     anchor="w").pack(padx=14, pady=(12, 2), anchor="w")
        ctk.CTkLabel(ucard, text=f"🏷   {user['role']}",
                     font=ctk.CTkFont(size=11),
                     text_color=CLR_TEXT_MUTED, anchor="w").pack(padx=14, anchor="w")

        balance_text = f"💳   PKR {user['balance']:,.2f}"
        self.balance_label = ctk.CTkLabel(
            ucard, text=balance_text,
            font=ctk.CTkFont(size=11),
            text_color=CLR_SUCCESS, anchor="w"
        )
        self.balance_label.pack(padx=14, pady=(2, 12), anchor="w")

        def nav(label, cmd):
            ctk.CTkButton(
                sidebar, text=label, height=40,
                fg_color="transparent", hover_color=CLR_ACCENT,
                anchor="w", text_color="white", command=cmd
            ).pack(fill="x", padx=10, pady=3)

        nav("🔍   Find a Ride",   self._view_find_ride)
        nav("📋   My Bookings",   self._view_my_bookings)

        if user["role"] == "Driver":
            nav("🚗   Offer a Ride", self._view_offer_ride)
            nav("📊   My Rides",     self._view_driver_rides)

        nav("⭐   Rate a Ride",   self._view_rate_ride)

        ctk.CTkButton(
            sidebar, text="🚪   Sign Out", height=40,
            fg_color=CLR_DANGER, hover_color="#b91c1c",
            command=self.show_login
        ).pack(side="bottom", fill="x", padx=10, pady=20)

        # ── Workspace ─────────────────────────────────────────────────────
        self.workspace = ctk.CTkFrame(self.container, fg_color="transparent")
        self.workspace.pack(side="right", fill="both", expand=True,
                            padx=26, pady=26)

        self._view_find_ride()

    def _clear_workspace(self):
        for w in self.workspace.winfo_children():
            w.destroy()

    # ─────────────────────────────────────────────────────────────────────────
    # VIEW: FIND A RIDE
    # ─────────────────────────────────────────────────────────────────────────

    def _view_find_ride(self):
        self._clear_workspace()
        section_title(self.workspace, "🔍   Available Rides")

        scroll = ctk.CTkScrollableFrame(self.workspace, fg_color="transparent")
        scroll.pack(fill="both", expand=True)

        loading = ctk.CTkLabel(scroll, text="Loading rides…",
                               text_color=CLR_TEXT_MUTED)
        loading.pack(pady=40)

        def done(rides):
            loading.destroy()
            if not rides:
                ctk.CTkLabel(
                    scroll,
                    text="No rides available right now. Check back soon!",
                    text_color=CLR_TEXT_MUTED,
                    font=ctk.CTkFont(size=14)
                ).pack(pady=60)
                return
            for ride in rides:
                self._ride_card(scroll, ride)

        self._run_async(db.fetch_available_rides, on_done=done)

    def _ride_card(self, parent, ride: dict):
        card = ctk.CTkFrame(parent, fg_color=CLR_CARD, corner_radius=10)
        card.pack(fill="x", pady=6, ipady=4)

        info = ctk.CTkFrame(card, fg_color="transparent")
        info.pack(side="left", padx=16, pady=12, fill="both", expand=True)

        ctk.CTkLabel(info, text=f"👤   {ride['driver']}",
                     font=ctk.CTkFont(size=13, weight="bold"),
                     anchor="w").pack(anchor="w")
        ctk.CTkLabel(info,
                     text=f"📍   {ride['pickup']}   ➜   {ride['dropoff']}",
                     font=ctk.CTkFont(size=12),
                     text_color=CLR_TEXT_MUTED, anchor="w").pack(anchor="w", pady=(2, 0))
        ctk.CTkLabel(info,
                     text=f"🕐   {ride['departure']}   |   💺   {ride['seats']} seats   |   💵   PKR {ride['fare']}/seat",
                     font=ctk.CTkFont(size=11),
                     text_color=CLR_TEXT_MUTED, anchor="w").pack(anchor="w", pady=(2, 0))

        ctk.CTkButton(
            card, width=110, text="Book Seat",
            fg_color=CLR_PRIMARY, hover_color="#2563eb",
            command=lambda r=ride: self._book_dialog(r)
        ).pack(side="right", padx=16)

    def _book_dialog(self, ride: dict):
        if self.current_user["id"] == ride.get("driver_id"):
            messagebox.showwarning("Action Blocked",
                                   "You cannot book your own offered ride.")
            return

        msg = (
            f"Confirm booking?\n\n"
            f"Route:   {ride['pickup']} → {ride['dropoff']}\n"
            f"Driver:  {ride['driver']}\n"
            f"Fare:    PKR {ride['fare']:.2f}\n\n"
            f"Your wallet: PKR {self.current_user['balance']:,.2f}"
        )
        if not messagebox.askyesno("Confirm Booking", msg):
            return

        def done(result):
            success, text = result
            if success:
                self.current_user["balance"] = max(
                    0.0, self.current_user["balance"] - ride["fare"]
                )
                self._update_wallet_ui()
                messagebox.showinfo("Booking Confirmed ✅", text)
                self._view_find_ride()
            else:
                messagebox.showerror("Booking Failed", text)

        self._run_async(db.book_a_seat, ride["id"],
                        self.current_user["id"], 1, on_done=done)

    # ─────────────────────────────────────────────────────────────────────────
    # VIEW: OFFER A RIDE
    # ─────────────────────────────────────────────────────────────────────────

    def _view_offer_ride(self):
        self._clear_workspace()
        section_title(self.workspace, "🚗   Offer a Ride")

        card = ctk.CTkFrame(self.workspace, fg_color=CLR_CARD, corner_radius=12)
        card.pack(fill="x", padx=4, pady=4)

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(padx=24, pady=16, fill="x")

        status_lbl = ctk.CTkLabel(inner, text="Loading locations…",
                                  text_color=CLR_TEXT_MUTED)
        status_lbl.pack()

        def populate(locations):
            status_lbl.destroy()

            if not locations:
                ctk.CTkLabel(
                    inner,
                    text="⚠️   No locations found.\nMake sure database seeding scripts are run in SSMS.",
                    text_color=CLR_DANGER, justify="left"
                ).pack(pady=20)
                return

            loc_names = [f"{l['name']} ({l['city']})" for l in locations]
            loc_ids   = [l["id"] for l in locations]

            ctk.CTkLabel(inner, text="Pickup Location",
                         font=ctk.CTkFont(size=12),
                         text_color=CLR_TEXT_MUTED, anchor="w").pack(fill="x", padx=2)
            pickup_var = ctk.StringVar(value=loc_names[0])
            ctk.CTkOptionMenu(inner, width=420, values=loc_names,
                              variable=pickup_var).pack(pady=(2, 10))

            ctk.CTkLabel(inner, text="Dropoff Location",
                         font=ctk.CTkFont(size=12),
                         text_color=CLR_TEXT_MUTED, anchor="w").pack(fill="x", padx=2)
            dropoff_var = ctk.StringVar(value=loc_names[-1])
            ctk.CTkOptionMenu(inner, width=420, values=loc_names,
                              variable=dropoff_var).pack(pady=(2, 10))

            seats_entry = labeled_entry(inner, "Available Seats (1–8)",
                                        "e.g. 3", width=420)
            fare_entry  = labeled_entry(inner, "Fare Per Seat (PKR)",
                                        "e.g. 500", width=420)

            ctk.CTkLabel(inner, text="Departure Date & Time",
                         font=ctk.CTkFont(size=12),
                         text_color=CLR_TEXT_MUTED, anchor="w").pack(fill="x", padx=2)
            dep_entry = ctk.CTkEntry(inner, width=420, height=40,
                                     placeholder_text="YYYY-MM-DD HH:MM")
            dep_entry.insert(0, datetime.now().strftime("%Y-%m-%d %H:%M"))
            dep_entry.pack(pady=(2, 10))

            def submit():
                pname = pickup_var.get()
                dname = dropoff_var.get()
                if pname == dname:
                    messagebox.showwarning("Invalid Route",
                                           "Pickup and dropoff cannot be the same.")
                    return
                try:
                    seats = int(seats_entry.get().strip())
                    if not (1 <= seats <= 8):
                        raise ValueError
                except ValueError:
                    messagebox.showwarning("Invalid Seats",
                                           "Enter a whole number between 1 and 8.")
                    return

                try:
                    fare = float(fare_entry.get().strip())
                    if fare <= 0:
                        raise ValueError
                except ValueError:
                    messagebox.showwarning("Invalid Fare",
                                           "Please enter a valid positive fare amount.")
                    return

                dep_str = dep_entry.get().strip()
                try:
                    datetime.strptime(dep_str, "%Y-%m-%d %H:%M")
                except ValueError:
                    messagebox.showwarning("Invalid Date/Time",
                                           "Use format YYYY-MM-DD HH:MM  e.g. 2026-06-15 08:30")
                    return

                p_id = loc_ids[loc_names.index(pname)]
                d_id = loc_ids[loc_names.index(dname)]

                btn.configure(state="disabled", text="Publishing…")

                def done(result):
                    success, msg = result
                    btn.configure(state="normal", text="Publish Ride Offer 🚀")
                    if success:
                        messagebox.showinfo("Ride Published ✅", msg)
                        self._view_find_ride()
                    else:
                        messagebox.showerror("Failed", msg)

                # FIX: pass fare as argument (was missing in original)
                self._run_async(
                    db.offer_a_ride,
                    self.current_user["id"],
                    p_id, d_id, dep_str, seats, fare,
                    on_done=done
                )

            btn = ctk.CTkButton(inner, width=420, height=44,
                                text="Publish Ride Offer 🚀",
                                fg_color=CLR_SUCCESS, hover_color="#059669",
                                command=submit)
            btn.pack(pady=(8, 4))

        self._run_async(db.fetch_locations, on_done=populate)

    # ─────────────────────────────────────────────────────────────────────────
    # VIEW: MY BOOKINGS
    # ─────────────────────────────────────────────────────────────────────────

    def _view_my_bookings(self):
        self._clear_workspace()
        section_title(self.workspace, "📋   My Bookings")

        scroll = ctk.CTkScrollableFrame(self.workspace, fg_color="transparent")
        scroll.pack(fill="both", expand=True)

        loading = ctk.CTkLabel(scroll, text="Loading bookings…",
                               text_color=CLR_TEXT_MUTED)
        loading.pack(pady=40)

        def done(bookings):
            loading.destroy()
            if not bookings:
                ctk.CTkLabel(
                    scroll,
                    text="You have no bookings yet.\nFind a ride and book a seat!",
                    text_color=CLR_TEXT_MUTED,
                    font=ctk.CTkFont(size=14), justify="center"
                ).pack(pady=60)
                return
            for b in bookings:
                card = ctk.CTkFrame(scroll, fg_color=CLR_CARD, corner_radius=10)
                card.pack(fill="x", pady=6, ipady=6)
                left = ctk.CTkFrame(card, fg_color="transparent")
                left.pack(side="left", padx=16, pady=10, fill="both", expand=True)
                ctk.CTkLabel(
                    left,
                    text=f"Booking #{b['booking_id']}  ·  {status_badge(b['status'])}",
                    font=ctk.CTkFont(size=13, weight="bold"),
                    anchor="w"
                ).pack(anchor="w")
                ctk.CTkLabel(
                    left,
                    text=f"📍   {b['pickup']}   ➜   {b['dropoff']}",
                    text_color=CLR_TEXT_MUTED, anchor="w"
                ).pack(anchor="w", pady=(3, 0))
                ctk.CTkLabel(
                    left,
                    text=f"👤   Driver: {b['driver']}   |   💺   {b['seats']} seat(s)   |   💵   PKR {b['fare']:.2f}",
                    text_color=CLR_TEXT_MUTED,
                    font=ctk.CTkFont(size=11), anchor="w"
                ).pack(anchor="w", pady=(2, 0))
                ctk.CTkLabel(
                    left,
                    text=f"🕐   {b['booked_at']}",
                    text_color="#64748b",
                    font=ctk.CTkFont(size=10), anchor="w"
                ).pack(anchor="w", pady=(2, 0))

        self._run_async(db.fetch_passenger_bookings,
                        self.current_user["id"], on_done=done)

    # ─────────────────────────────────────────────────────────────────────────
    # VIEW: DRIVER RIDES
    # ─────────────────────────────────────────────────────────────────────────

    def _view_driver_rides(self):
        self._clear_workspace()
        section_title(self.workspace, "📊   My Rides & Earnings")

        scroll = ctk.CTkScrollableFrame(self.workspace, fg_color="transparent")
        scroll.pack(fill="both", expand=True)

        loading = ctk.CTkLabel(scroll, text="Loading ride history…",
                               text_color=CLR_TEXT_MUTED)
        loading.pack(pady=40)

        def done(rides):
            loading.destroy()
            if not rides:
                ctk.CTkLabel(
                    scroll,
                    text="No rides found yet. Offer your first ride!",
                    text_color=CLR_TEXT_MUTED,
                    font=ctk.CTkFont(size=14)
                ).pack(pady=60)
                return

            total = sum(r["earnings"] for r in rides)
            ctk.CTkLabel(
                scroll,
                text=f"💰   Total Earnings:   PKR {total:,.2f}",
                font=ctk.CTkFont(size=15, weight="bold"),
                text_color=CLR_SUCCESS
            ).pack(anchor="w", pady=(0, 10))

            for r in rides:
                card = ctk.CTkFrame(scroll, fg_color=CLR_CARD, corner_radius=10)
                card.pack(fill="x", pady=6, ipady=6)
                left = ctk.CTkFrame(card, fg_color="transparent")
                left.pack(side="left", padx=16, pady=10, fill="both", expand=True)
                ctk.CTkLabel(
                    left,
                    text=f"Ride #{r['ride_id']}  ·  {status_badge(r['status'])}",
                    font=ctk.CTkFont(size=13, weight="bold"),
                    anchor="w"
                ).pack(anchor="w")
                ctk.CTkLabel(
                    left,
                    text=f"📍   {r['pickup']}   ➜   {r['dropoff']}",
                    text_color=CLR_TEXT_MUTED, anchor="w"
                ).pack(anchor="w", pady=(3, 0))
                ctk.CTkLabel(
                    left,
                    text=f"🕐   {r['departure']}   |   💺   {r['seats_booked']} booked   |   💰   PKR {r['earnings']:.2f}",
                    text_color=CLR_TEXT_MUTED,
                    font=ctk.CTkFont(size=11), anchor="w"
                ).pack(anchor="w", pady=(2, 0))

        self._run_async(db.fetch_driver_rides,
                        self.current_user["id"], on_done=done)

    # ─────────────────────────────────────────────────────────────────────────
    # VIEW: RATE A RIDE
    # ─────────────────────────────────────────────────────────────────────────

    def _view_rate_ride(self):
        self._clear_workspace()
        section_title(self.workspace, "⭐   Rate a Ride")

        card = ctk.CTkFrame(self.workspace, fg_color=CLR_CARD, corner_radius=12)
        card.pack(fill="x", padx=4, pady=4, ipady=10)

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(padx=24, pady=12, fill="x")

        ctk.CTkLabel(
            inner,
            text="Rate your trip and help improve the KhpalRide community.",
            text_color=CLR_TEXT_MUTED
        ).pack(anchor="w", pady=(0, 14))

        ride_id_entry   = labeled_entry(inner, "Ride ID (from your booking)",
                                        "e.g. 1", width=420)
        driver_id_entry = labeled_entry(inner, "Driver's User ID",
                                        "e.g. 2", width=420)

        ctk.CTkLabel(inner, text="Your Rating  (1 = poor  →  5 = excellent)",
                     font=ctk.CTkFont(size=12),
                     text_color=CLR_TEXT_MUTED, anchor="w").pack(fill="x", padx=2)

        star_var = ctk.IntVar(value=5)
        slider   = ctk.CTkSlider(inner, from_=1, to=5, number_of_steps=4,
                                  width=420, variable=star_var)
        slider.pack(pady=(2, 4), anchor="w")

        star_lbl = ctk.CTkLabel(inner, text="⭐⭐⭐⭐⭐   5 / 5",
                                text_color=CLR_WARNING)
        star_lbl.pack(anchor="w", pady=(0, 10))

        def update_stars(val):
            n = int(float(val))
            star_lbl.configure(text=f"{'⭐' * n}   {n} / 5")

        slider.configure(command=update_stars)

        review_entry = labeled_entry(inner, "Review  (optional)",
                                     "Describe your experience…", width=420)

        def submit():
            try:
                rid = int(ride_id_entry.get().strip())
                did = int(driver_id_entry.get().strip())
            except ValueError:
                messagebox.showwarning("Invalid Input",
                                       "Ride ID and Driver ID must be numbers.")
                return

            score  = int(star_var.get())
            review = review_entry.get().strip()

            btn.configure(state="disabled", text="Submitting…")

            def done(result):
                success, msg = result
                btn.configure(state="normal", text="Submit Rating ✔️")
                if success:
                    messagebox.showinfo("Rating Saved ✅", msg)
                    ride_id_entry.delete(0, "end")
                    driver_id_entry.delete(0, "end")
                    review_entry.delete(0, "end")
                    star_var.set(5)
                    update_stars(5)
                else:
                    messagebox.showerror("Rating Failed", msg)

            self._run_async(db.submit_rating,
                            rid, self.current_user["id"], did, score, review,
                            on_done=done)

        btn = ctk.CTkButton(inner, width=420, height=44,
                            text="Submit Rating ✔️",
                            fg_color=CLR_WARNING, text_color="black",
                            hover_color="#d97706", command=submit)
        btn.pack(pady=(8, 4))


if __name__ == "__main__":
    app = KhpalRideApp()
    app.mainloop()
