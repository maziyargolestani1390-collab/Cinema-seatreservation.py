import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import date, timedelta
from pathlib import Path
APP_TITLE = "Cinema Pro | سیستم مدیریت رزرو سینما"
DB_FILE = Path(__file__).with_name("cinema_database.db")
BG = "#101827"
PANEL = "#192538"
PANEL_LIGHT = "#22334B"
ACCENT = "#6C8CFF"
GREEN = "#20B486"
RED = "#EF5B65"
YELLOW = "#F4B942"
WHITE = "#F4F7FC"
MUTED = "#A7B4C8"
ROWS = 6
COLS = 8
SEAT_PRICE = 120_000
class Database:
    def __init__(self):
        self.conn = sqlite3.connect(DB_FILE)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON")
        self.create_tables()
        self.initialize_data()
    def create_tables(self):
        with self.conn:
            self.conn.executescript("""
                CREATE TABLE IF NOT EXISTS movies (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL UNIQUE,
                    genre TEXT NOT NULL,
                    duration INTEGER NOT NULL
                );

                CREATE TABLE IF NOT EXISTS shows (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    movie_id INTEGER NOT NULL,
                    show_date TEXT NOT NULL,
                    show_time TEXT NOT NULL,
                    price INTEGER NOT NULL,
                    FOREIGN KEY(movie_id) REFERENCES movies(id),
                    UNIQUE(movie_id, show_date, show_time)
                );

                CREATE TABLE IF NOT EXISTS bookings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    customer TEXT NOT NULL,
                    phone TEXT NOT NULL,
                    show_id INTEGER NOT NULL,
                    total INTEGER NOT NULL,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY(show_id) REFERENCES shows(id)
                );

                CREATE TABLE IF NOT EXISTS tickets (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    booking_id INTEGER NOT NULL,
                    seat TEXT NOT NULL,
                    FOREIGN KEY(booking_id)
                        REFERENCES bookings(id) ON DELETE CASCADE,
                    UNIQUE(booking_id, seat)
                );

                CREATE TABLE IF NOT EXISTS seat_reservations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    show_id INTEGER NOT NULL,
                    seat TEXT NOT NULL,
                    booking_id INTEGER NOT NULL,
                    FOREIGN KEY(show_id) REFERENCES shows(id),
                    FOREIGN KEY(booking_id)
                        REFERENCES bookings(id) ON DELETE CASCADE,
                    UNIQUE(show_id, seat)
                );
            """)
    def initialize_data(self):
        movies = [
            ("آخرین ستاره", "علمی تخیلی", 120),
            ("راز نیمه شب", "معمایی", 105),
            ("خنده در باران", "کمدی", 95),
            ("مسیر قهرمانی", "درام", 115)
        ]

        with self.conn:
            for movie in movies:
                self.conn.execute("""
                    INSERT OR IGNORE INTO movies
                    (title, genre, duration)
                    VALUES (?, ?, ?)
                """, movie)
            movie_rows = self.conn.execute(
                "SELECT id FROM movies"
            ).fetchall()
            for movie in movie_rows:
                for day in range(7):
                    show_date = (
                        date.today() + timedelta(days=day)
                    ).isoformat()
                    for show_time in ("14:00", "17:00", "20:00"):
                        self.conn.execute("""
                            INSERT OR IGNORE INTO shows
                            (movie_id, show_date, show_time, price)
                            VALUES (?, ?, ?, ?)
                        """, (
                            movie["id"],
                            show_date,
                            show_time,
                            SEAT_PRICE
                        ))
    def get_movies(self):
        return self.conn.execute(
            "SELECT * FROM movies ORDER BY id"
        ).fetchall()
    def get_shows(self, movie_id):
        return self.conn.execute("""
            SELECT * FROM shows
            WHERE movie_id = ?
            ORDER BY show_date, show_time
        """, (movie_id,)).fetchall()

    def get_reserved_seats(self, show_id):
        rows = self.conn.execute("""
            SELECT seat FROM seat_reservations
            WHERE show_id = ?
        """, (show_id,)).fetchall()

        return {row["seat"] for row in rows}

    def reserve(self, customer, phone, show_id, seats, price):

        total = len(seats) * price

        try:
            with self.conn:
                cursor = self.conn.execute("""
                    INSERT INTO bookings
                    (customer, phone, show_id, total)
                    VALUES (?, ?, ?, ?)
                """, (customer, phone, show_id, total))

                booking_id = cursor.lastrowid

                for seat in seats:
                    self.conn.execute("""
                        INSERT INTO tickets
                        (booking_id, seat)
                        VALUES (?, ?)
                    """, (booking_id, seat))

                    self.conn.execute("""
                        INSERT INTO seat_reservations
                        (show_id, seat, booking_id)
                        VALUES (?, ?, ?)
                    """, (show_id, seat, booking_id))

            return booking_id

        except sqlite3.IntegrityError:
            raise ValueError(
                "حداقل یکی از صندلی‌های انتخاب‌شده قبلاً رزرو شده است."
            )

    def get_bookings(self):

        return self.conn.execute("""
            SELECT
                b.id,
                b.customer,
                b.phone,
                b.total,
                b.created_at,
                s.show_date,
                s.show_time,
                m.title,
                GROUP_CONCAT(t.seat, ', ') AS seats
            FROM bookings b
            JOIN shows s ON b.show_id = s.id
            JOIN movies m ON s.movie_id = m.id
            JOIN tickets t ON b.id = t.booking_id
            GROUP BY b.id
            ORDER BY b.id DESC
        """).fetchall()

    def cancel_booking(self, booking_id):

        with self.conn:
            self.conn.execute("""
                DELETE FROM bookings
                WHERE id = ?
            """, (booking_id,))

    def get_statistics(self):

        bookings = self.conn.execute(
            "SELECT COUNT(*) FROM bookings"
        ).fetchone()[0]

        tickets = self.conn.execute(
            "SELECT COUNT(*) FROM tickets"
        ).fetchone()[0]

        income = self.conn.execute(
            "SELECT COALESCE(SUM(total), 0) FROM bookings"
        ).fetchone()[0]

        return bookings, tickets, income

    def close(self):
        self.conn.close()


# =========================================================
# برنامه اصلی
# =========================================================

class CinemaApp:

    def __init__(self, root):

        self.root = root
        self.root.title(APP_TITLE)
        self.root.geometry("1250x820")
        self.root.minsize(1050, 700)
        self.root.configure(bg=BG)

        self.db = Database()

        self.movies = []
        self.shows = []
        self.selected_seats = set()
        self.seat_buttons = {}

        self.current_show_id = None
        self.current_price = SEAT_PRICE

        self.setup_style()
        self.build_interface()
        self.load_movies()
        self.refresh_dashboard()
        self.refresh_bookings()

        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    # -----------------------------------------------------
    # ظاهر برنامه
    # -----------------------------------------------------

    def setup_style(self):

        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "Treeview",
            background=PANEL,
            foreground=WHITE,
            fieldbackground=PANEL,
            rowheight=32,
            font=("Segoe UI", 10)
        )

        style.configure(
            "Treeview.Heading",
            background=PANEL_LIGHT,
            foreground=WHITE,
            font=("Segoe UI", 10, "bold")
        )

        style.map(
            "Treeview",
            background=[("selected", ACCENT)],
            foreground=[("selected", "white")]
        )

        style.configure(
            "TCombobox",
            padding=8,
            font=("Segoe UI", 10)
        )

    def make_button(self, parent, text, command,
                    color=ACCENT, width=None):

        return tk.Button(
            parent,
            text=text,
            command=command,
            bg=color,
            fg="white",
            activebackground=color,
            activeforeground="white",
            relief="flat",
            bd=0,
            cursor="hand2",
            font=("Segoe UI", 10, "bold"),
            padx=15,
            pady=9,
            width=width
        )

    def build_interface(self):

        # سربرگ
        header = tk.Frame(self.root, bg=BG)
        header.pack(fill="x", padx=25, pady=(20, 12))

        tk.Label(
            header,
            text="CINEMA PRO",
            bg=BG,
            fg=ACCENT,
            font=("Segoe UI", 25, "bold")
        ).pack(side="left")

        tk.Label(
            header,
            text="سیستم هوشمند مدیریت و رزرو صندلی سینما",
            bg=BG,
            fg=WHITE,
            font=("Segoe UI", 12)
        ).pack(side="right", pady=10)

        # داشبورد آماری
        self.stats_frame = tk.Frame(self.root, bg=BG)
        self.stats_frame.pack(fill="x", padx=25, pady=10)

        self.stat_labels = {}

        stats = [
            ("bookings", "تعداد رزروها", ACCENT),
            ("tickets", "تعداد بلیت‌ها", GREEN),
            ("income", "درآمد کل", YELLOW)
        ]

        for key, title, color in stats:

            card = tk.Frame(
                self.stats_frame,
                bg=PANEL,
                padx=20,
                pady=15
            )

            card.pack(
                side="left",
                fill="both",
                expand=True,
                padx=6
            )

            tk.Label(
                card,
                text=title,
                bg=PANEL,
                fg=MUTED,
                font=("Segoe UI", 10)
            ).pack(anchor="e")

            value = tk.Label(
                card,
                text="0",
                bg=PANEL,
                fg=color,
                font=("Segoe UI", 20, "bold")
            )

            value.pack(anchor="e", pady=(5, 0))
            self.stat_labels[key] = value

        # انتخاب فیلم و سانس
        selection = tk.Frame(
            self.root,
            bg=PANEL,
            padx=18,
            pady=15
        )

        selection.pack(fill="x", padx=25, pady=10)

        tk.Label(
            selection,
            text="انتخاب فیلم:",
            bg=PANEL,
            fg=WHITE,
            font=("Segoe UI", 10, "bold")
        ).pack(side="right", padx=8)

        self.movie_var = tk.StringVar()

        self.movie_combo = ttk.Combobox(
            selection,
            textvariable=self.movie_var,
            state="readonly",
            width=25
        )

        self.movie_combo.pack(side="right", padx=8)
        self.movie_combo.bind(
            "<<ComboboxSelected>>",
            self.on_movie_change
        )

        tk.Label(
            selection,
            text="انتخاب سانس:",
            bg=PANEL,
            fg=WHITE,
            font=("Segoe UI", 10, "bold")
        ).pack(side="right", padx=(25, 8))

        self.show_var = tk.StringVar()

        self.show_combo = ttk.Combobox(
            selection,
            textvariable=self.show_var,
            state="readonly",
            width=25
        )

        self.show_combo.pack(side="right", padx=8)

        self.show_combo.bind(
            "<<ComboboxSelected>>",
            self.on_show_change
        )

        self.price_label = tk.Label(
            selection,
            text="قیمت هر بلیت: 0 تومان",
            bg=PANEL,
            fg=YELLOW,
            font=("Segoe UI", 10, "bold")
        )

        self.price_label.pack(side="left", padx=10)

        # محتوای اصلی
        content = tk.Frame(self.root, bg=BG)
        content.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=10
        )

        # نقشه صندلی
        self.seat_panel = tk.Frame(
            content,
            bg=PANEL,
            padx=20,
            pady=20
        )

        self.seat_panel.pack(
            side="left",
            fill="both",
            expand=True,
            padx=(0, 10)
        )

        tk.Label(
            self.seat_panel,
            text="انتخاب صندلی",
            bg=PANEL,
            fg=WHITE,
            font=("Segoe UI", 15, "bold")
        ).pack(pady=(0, 15))

        screen = tk.Label(
            self.seat_panel,
            text="S C R E E N",
            bg="#344968",
            fg=WHITE,
            font=("Segoe UI", 11, "bold"),
            pady=10
        )

        screen.pack(fill="x", padx=25, pady=(0, 25))

        self.seats_frame = tk.Frame(
            self.seat_panel,
            bg=PANEL
        )

        self.seats_frame.pack(pady=5)

        self.create_seat_map()

        # راهنمای رنگ‌ها
        legend = tk.Frame(self.seat_panel, bg=PANEL)
        legend.pack(pady=20)

        self.create_legend(legend, GREEN, "آزاد")
        self.create_legend(legend, ACCENT, "انتخاب‌شده")
        self.create_legend(legend, RED, "رزروشده")

        self.selection_label = tk.Label(
            self.seat_panel,
            text="صندلی انتخاب‌شده: 0",
            bg=PANEL,
            fg=WHITE,
            font=("Segoe UI", 11, "bold")
        )

        self.selection_label.pack(pady=5)

        self.total_label = tk.Label(
            self.seat_panel,
            text="مبلغ کل: 0 تومان",
            bg=PANEL,
            fg=YELLOW,
            font=("Segoe UI", 14, "bold")
        )

        self.total_label.pack(pady=5)

        # پنل رزرو
        booking_panel = tk.Frame(
            content,
            bg=PANEL,
            width=310,
            padx=18,
            pady=20
        )

        booking_panel.pack(
            side="right",
            fill="y"
        )

        booking_panel.pack_propagate(False)

        tk.Label(
            booking_panel,
            text="اطلاعات مشتری",
            bg=PANEL,
            fg=WHITE,
            font=("Segoe UI", 15, "bold")
        ).pack(pady=(0, 20))

        self.customer_entry = self.create_entry(
            booking_panel,
            "نام و نام خانوادگی"
        )

        self.phone_entry = self.create_entry(
            booking_panel,
            "شماره تماس"
        )

        self.make_button(
            booking_panel,
            "ثبت نهایی رزرو",
            self.reserve_seats,
            GREEN
        ).pack(fill="x", pady=(15, 8))

        self.make_button(
            booking_panel,
            "پاک کردن انتخاب‌ها",
            self.clear_selection,
            PANEL_LIGHT
        ).pack(fill="x", pady=5)

        tk.Label(
            booking_panel,
            text="راهنمای رزرو",
            bg=PANEL,
            fg=YELLOW,
            font=("Segoe UI", 11, "bold")
        ).pack(pady=(35, 10))

        guide = (
            "۱. فیلم موردنظر را انتخاب کنید.\n\n"
            "۲. سانس مناسب را انتخاب کنید.\n\n"
            "۳. روی صندلی‌های آزاد کلیک کنید.\n\n"
            "۴. مشخصات مشتری را وارد کنید.\n\n"
            "۵. دکمه ثبت رزرو را بزنید."
        )

        tk.Label(
            booking_panel,
            text=guide,
            bg=PANEL,
            fg=MUTED,
            justify="right",
            font=("Segoe UI", 10)
        ).pack(anchor="e")

        # بخش فهرست رزروها
        bottom = tk.Frame(self.root, bg=BG)
        bottom.pack(fill="both", padx=25, pady=(5, 20))

        tk.Label(
            bottom,
            text="آخرین رزروها",
            bg=BG,
            fg=WHITE,
            font=("Segoe UI", 13, "bold")
        ).pack(anchor="e", pady=8)

        columns = (
            "id", "customer", "movie",
            "date", "time", "seats", "total"
        )

        self.booking_tree = ttk.Treeview(
            bottom,
            columns=columns,
            show="headings",
            height=5
        )

        headings = {
            "id": "کد",
            "customer": "مشتری",
            "movie": "فیلم",
            "date": "تاریخ",
            "time": "سانس",
            "seats": "صندلی‌ها",
            "total": "مبلغ (تومان)"
        }

        widths = {
            "id": 50,
            "customer": 130,
            "movie": 140,
            "date": 100,
            "time": 75,
            "seats": 130,
            "total": 120
        }

        for col in columns:
            self.booking_tree.heading(
                col,
                text=headings[col]
            )

            self.booking_tree.column(
                col,
                width=widths[col],
                anchor="center"
            )

        self.booking_tree.pack(fill="x")

        self.make_button(
            bottom,
            "لغو رزرو انتخاب‌شده",
            self.cancel_selected_booking,
            RED
        ).pack(anchor="e", pady=10)

    # -----------------------------------------------------
    # ابزارهای رابط کاربری
    # -----------------------------------------------------

    def create_entry(self, parent, placeholder):

        frame = tk.Frame(parent, bg=PANEL)
        frame.pack(fill="x", pady=8)

        entry = tk.Entry(
            frame,
            bg=PANEL_LIGHT,
            fg=WHITE,
            insertbackground=WHITE,
            relief="flat",
            font=("Segoe UI", 11),
            justify="right"
        )

        entry.pack(fill="x", ipady=10)

        entry.insert(0, placeholder)

        entry.bind(
            "<FocusIn>",
            lambda event: (
                entry.delete(0, "end")
                if entry.get() == placeholder else None
            )
        )

        entry.placeholder = placeholder

        return entry

    def create_legend(self, parent, color, title):

        item = tk.Frame(parent, bg=PANEL)
        item.pack(side="left", padx=12)

        tk.Label(
            item,
            text="  ",
            bg=color,
            padx=7,
            pady=5
        ).pack(side="left", padx=4)

        tk.Label(
            item,
            text=title,
            bg=PANEL,
            fg=WHITE,
            font=("Segoe UI", 9)
        ).pack(side="left")

    # -----------------------------------------------------
    # ساخت نقشه صندلی‌ها
    # -----------------------------------------------------

    def create_seat_map(self):

        for widget in self.seats_frame.winfo_children():
            widget.destroy()

        self.seat_buttons.clear()

        for row in range(ROWS):

            row_letter = chr(65 + row)

            tk.Label(
                self.seats_frame,
                text=row_letter,
                bg=PANEL,
                fg=MUTED,
                width=3
            ).grid(row=row, column=0, padx=5)

            for col in range(1, COLS + 1):

                seat = f"{row_letter}{col}"

                btn = tk.Button(
                    self.seats_frame,
                    text=str(col),
                    width=4,
                    height=2,
                    relief="flat",
                    bd=0,
                    cursor="hand2",
                    font=("Segoe UI", 9, "bold"),
                    command=lambda s=seat: self.toggle_seat(s)
                )

                btn.grid(
                    row=row,
                    column=col,
                    padx=4,
                    pady=5
                )

                self.seat_buttons[seat] = btn

    def refresh_seats(self):

        if self.current_show_id is None:
            return

        reserved = self.db.get_reserved_seats(
            self.current_show_id
        )

        self.selected_seats.intersection_update(
            set(self.seat_buttons) - reserved
        )

        for seat, button in self.seat_buttons.items():

            if seat in reserved:
                color = RED
                button.config(
                    state="disabled",
                    bg=color,
                    fg=WHITE
                )

            elif seat in self.selected_seats:
                button.config(
                    state="normal",
                    bg=ACCENT,
                    fg=WHITE
                )

            else:
                button.config(
                    state="normal",
                    bg=GREEN,
                    fg=WHITE
                )

        self.update_total()

    def toggle_seat(self, seat):

        if self.current_show_id is None:
            return

        reserved = self.db.get_reserved_seats(
            self.current_show_id
        )

        if seat in reserved:
            return

        if seat in self.selected_seats:
            self.selected_seats.remove(seat)
        else:
            self.selected_seats.add(seat)

        self.refresh_seats()

    def clear_selection(self):

        self.selected_seats.clear()
        self.refresh_seats()

    def update_total(self):

        count = len(self.selected_seats)
        total = count * self.current_price

        self.selection_label.config(
            text=f"صندلی انتخاب‌شده: {count}"
        )

        self.total_label.config(
            text=f"مبلغ کل: {total:,} تومان"
        )

    # -----------------------------------------------------
    # مدیریت فیلم‌ها و سانس‌ها
    # -----------------------------------------------------

    def load_movies(self):

        self.movies = self.db.get_movies()

        self.movie_combo["values"] = [
            movie["title"] for movie in self.movies
        ]

        if self.movies:
            self.movie_combo.current(0)
            self.on_movie_change()

    def on_movie_change(self, event=None):

        index = self.movie_combo.current()

        if index < 0:
            return

        movie = self.movies[index]

        self.shows = self.db.get_shows(movie["id"])

        self.show_combo["values"] = [
            f'{show["show_date"]} | {show["show_time"]}'
            for show in self.shows
        ]

        if self.shows:
            self.show_combo.current(0)
            self.on_show_change()
        else:
            self.current_show_id = None
            self.selected_seats.clear()
            self.refresh_seats()

    def on_show_change(self, event=None):

        index = self.show_combo.current()

        if index < 0:
            return

        show = self.shows[index]

        self.current_show_id = show["id"]
        self.current_price = show["price"]

        self.price_label.config(
            text=f'قیمت هر بلیت: {self.current_price:,} تومان'
        )

        self.selected_seats.clear()
        self.refresh_seats()

    # -----------------------------------------------------
    # ثبت رزرو
    # -----------------------------------------------------

    def reserve_seats(self):

        customer = self.customer_entry.get().strip()
        phone = self.phone_entry.get().strip()

        if not customer or customer == self.customer_entry.placeholder:
            messagebox.showwarning(
                "اطلاعات ناقص",
                "لطفاً نام مشتری را وارد کنید."
            )
            return

        if not phone or phone == self.phone_entry.placeholder:
            messagebox.showwarning(
                "اطلاعات ناقص",
                "لطفاً شماره تماس را وارد کنید."
            )
            return

        if len(phone) < 8 or not phone.isdigit():
            messagebox.showwarning(
                "شماره تماس نامعتبر",
                "شماره تماس باید فقط شامل ارقام باشد."
            )
            return

        if self.current_show_id is None:
            messagebox.showwarning(
                "انتخاب سانس",
                "ابتدا یک سانس انتخاب کنید."
            )
            return

        if not self.selected_seats:
            messagebox.showwarning(
                "انتخاب صندلی",
                "حداقل یک صندلی انتخاب کنید."
            )
            return

        seats = sorted(self.selected_seats)
        total = len(seats) * self.current_price

        confirm = messagebox.askyesno(
            "تأیید رزرو",
            f"مشتری: {customer}\n"
            f"صندلی‌ها: {', '.join(seats)}\n"
            f"تعداد بلیت: {len(seats)}\n"
            f"مبلغ نهایی: {total:,} تومان\n\n"
            "آیا رزرو تأیید می‌شود؟"
        )

        if not confirm:
            return

        try:
            booking_id = self.db.reserve(
                customer,
                phone,
                self.current_show_id,
                seats,
                self.current_price
            )

        except ValueError as error:
            messagebox.showerror("خطای رزرو", str(error))
            self.refresh_seats()
            return

        except sqlite3.Error as error:
            messagebox.showerror(
                "خطای پایگاه داده",
                f"ثبت رزرو انجام نشد:\n{error}"
            )
            return

        messagebox.showinfo(
            "رزرو موفق",
            f"رزرو با موفقیت ثبت شد.\n"
            f"کد پیگیری: {booking_id}\n"
            f"مبلغ: {total:,} تومان"
        )

        self.selected_seats.clear()
        self.refresh_seats()
        self.refresh_dashboard()
        self.refresh_bookings()

        self.customer_entry.delete(0, "end")
        self.phone_entry.delete(0, "end")

    # -----------------------------------------------------
    # فهرست رزروها
    # -----------------------------------------------------

    def refresh_bookings(self):

        for item in self.booking_tree.get_children():
            self.booking_tree.delete(item)

        for booking in self.db.get_bookings():

            self.booking_tree.insert(
                "",
                "end",
                values=(
                    booking["id"],
                    booking["customer"],
                    booking["title"],
                    booking["show_date"],
                    booking["show_time"],
                    booking["seats"],
                    f'{booking["total"]:,}'
                )
            )

    def cancel_selected_booking(self):

        selected = self.booking_tree.selection()

        if not selected:
            messagebox.showwarning(
                "انتخاب رزرو",
                "ابتدا یک رزرو از فهرست انتخاب کنید."
            )
            return

        values = self.booking_tree.item(
            selected[0],
            "values"
        )

        booking_id = int(values[0])

        confirm = messagebox.askyesno(
            "لغو رزرو",
            f"آیا از لغو رزرو شماره {booking_id} مطمئن هستید؟"
        )

        if not confirm:
            return

        try:
            self.db.cancel_booking(booking_id)

        except sqlite3.Error as error:
            messagebox.showerror(
                "خطا",
                f"لغو رزرو انجام نشد:\n{error}"
            )
            return

        messagebox.showinfo(
            "لغو موفق",
            "رزرو با موفقیت لغو شد."
        )

        self.refresh_bookings()
        self.refresh_dashboard()
        self.refresh_seats()

    # -----------------------------------------------------
    # داشبورد
    # -----------------------------------------------------

    def refresh_dashboard(self):

        bookings, tickets, income = self.db.get_statistics()

        self.stat_labels["bookings"].config(
            text=f"{bookings:,}"
        )

        self.stat_labels["tickets"].config(
            text=f"{tickets:,}"
        )

        self.stat_labels["income"].config(
            text=f"{income:,} تومان"
        )

    # -----------------------------------------------------
    # بستن برنامه
    # -----------------------------------------------------

    def on_close(self):

        self.db.close()
        self.root.destroy()


# =========================================================
# اجرای برنامه
# =========================================================

def main():

    root = tk.Tk()

    try:
        app = CinemaApp(root)
        root.mainloop()

    except Exception as error:
        messagebox.showerror(
            "خطای برنامه",
            f"برنامه با خطای غیرمنتظره مواجه شد:\n{error}"
        )


if __name__ == "__main__":
    main()
