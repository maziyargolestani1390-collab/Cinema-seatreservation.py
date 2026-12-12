import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3
import csv
import html
import webbrowser
from pathlib import Path
from datetime import datetime
from decimal import Decimal, InvalidOperation
# ============================================================
# COSTPRO - Industrial Cost Accounting
# Python Standard Library Only
# ============================================================

APP_NAME = "COSTPRO"
DB_PATH = Path(__file__).with_name("costpro.db")

BG = "#101827"
PANEL = "#18243a"
PANEL2 = "#22314c"
BORDER = "#30415e"
TEXT = "#f2f5fc"
MUTED = "#a7b4ca"
ACCENT = "#6c63e8"
GREEN = "#26b99a"
RED = "#e66b7b"

FONT = ("Segoe UI", 10)
FONT_BOLD = ("Segoe UI", 10, "bold")


# ============================================================
# ابزارهای عمومی
# ============================================================

def money(value):
    return f"{value:,.0f} تومان"


def number(value):
    return f"{value:,.2f}"


def parse_number(value, label, allow_zero=True):
    try:
        result = Decimal(str(value).strip().replace(",", ""))
    except (InvalidOperation, ValueError):
        raise ValueError(f"مقدار «{label}» معتبر نیست.")

    if not result.is_finite():
        raise ValueError(f"مقدار «{label}» معتبر نیست.")

    if result < 0:
        raise ValueError(f"مقدار «{label}» نمی‌تواند منفی باشد.")

    if not allow_zero and result <= 0:
        raise ValueError(f"مقدار «{label}» باید بیشتر از صفر باشد.")

    return result


def format_decimal(value):
    return float(value)


def safe_filename(text):
    return "".join(
        char for char in text
        if char.isalnum() or char in "-_"
    ) or "costpro_report"


# ============================================================
# پایگاه داده
# ============================================================

class CostDatabase:

    def __init__(self):
        self.initialize()

    def connect(self):
        db = sqlite3.connect(DB_PATH)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys = ON")
        return db

    def initialize(self):
        with self.connect() as db:

            db.execute("""
                CREATE TABLE IF NOT EXISTS job_costs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    order_no TEXT NOT NULL,
                    product TEXT NOT NULL,
                    quantity REAL NOT NULL,
                    material_cost REAL NOT NULL,
                    labor_hours REAL NOT NULL,
                    wage_rate REAL NOT NULL,
                    labor_cost REAL NOT NULL,
                    overhead_rate REAL NOT NULL,
                    other_overhead REAL NOT NULL,
                    overhead_cost REAL NOT NULL,
                    total_cost REAL NOT NULL,
                    unit_cost REAL NOT NULL,
                    selling_price REAL NOT NULL,
                    total_sales REAL NOT NULL,
                    total_profit REAL NOT NULL,
                    created_at TEXT NOT NULL
                )
            """)

            db.execute("""
                CREATE TABLE IF NOT EXISTS process_costs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    batch_no TEXT NOT NULL,
                    product TEXT NOT NULL,
                    beginning_units REAL NOT NULL,
                    started_units REAL NOT NULL,
                    completed_units REAL NOT NULL,
                    ending_units REAL NOT NULL,
                    beginning_material_cost REAL NOT NULL,
                    beginning_conversion_cost REAL NOT NULL,
                    added_material_cost REAL NOT NULL,
                    added_conversion_cost REAL NOT NULL,
                    material_completion REAL NOT NULL,
                    conversion_completion REAL NOT NULL,
                    material_eu REAL NOT NULL,
                    conversion_eu REAL NOT NULL,
                    material_cost_per_eu REAL NOT NULL,
                    conversion_cost_per_eu REAL NOT NULL,
                    completed_cost REAL NOT NULL,
                    ending_wip_cost REAL NOT NULL,
                    total_cost REAL NOT NULL,
                    cost_per_completed_unit REAL NOT NULL,
                    created_at TEXT NOT NULL
                )
            """)

    def save_job(self, data):
        columns = list(data.keys())
        placeholders = ", ".join("?" for _ in columns)

        with self.connect() as db:
            db.execute(
                f"""
                INSERT INTO job_costs ({", ".join(columns)})
                VALUES ({placeholders})
                """,
                list(data.values())
            )

    def save_process(self, data):
        columns = list(data.keys())
        placeholders = ", ".join("?" for _ in columns)

        with self.connect() as db:
            db.execute(
                f"""
                INSERT INTO process_costs ({", ".join(columns)})
                VALUES ({placeholders})
                """,
                list(data.values())
            )

    def jobs(self):
        with self.connect() as db:
            return db.execute("""
                SELECT * FROM job_costs ORDER BY id DESC
            """).fetchall()

    def processes(self):
        with self.connect() as db:
            return db.execute("""
                SELECT * FROM process_costs ORDER BY id DESC
            """).fetchall()

    def delete_job(self, record_id):
        with self.connect() as db:
            db.execute("DELETE FROM job_costs WHERE id=?", (record_id,))

    def delete_process(self, record_id):
        with self.connect() as db:
            db.execute("DELETE FROM process_costs WHERE id=?", (record_id,))

    def statistics(self):
        with self.connect() as db:
            jobs = db.execute("""
                SELECT COUNT(*) AS count,
                       COALESCE(SUM(total_cost), 0) AS cost,
                       COALESCE(SUM(total_profit), 0) AS profit
                FROM job_costs
            """).fetchone()

            processes = db.execute("""
                SELECT COUNT(*) AS count,
                       COALESCE(SUM(total_cost), 0) AS cost
                FROM process_costs
            """).fetchone()

        return jobs, processes


# ============================================================
# محاسبات هزینه‌یابی سفارش کار
# ============================================================

def calculate_job(values):

    order_no = values["order_no"].strip()
    product = values["product"].strip()

    if not order_no or not product:
        raise ValueError("شماره سفارش و نام محصول الزامی است.")

    quantity = parse_number(values["quantity"], "تعداد تولید", False)
    material = parse_number(values["material"], "مواد مستقیم")
    hours = parse_number(values["hours"], "ساعات کار")
    wage_rate = parse_number(values["wage_rate"], "نرخ دستمزد")
    overhead_rate = parse_number(values["overhead_rate"], "نرخ سربار ساعتی")
    other_overhead = parse_number(values["other_overhead"], "سایر سربار")
    selling_price = parse_number(values["selling_price"], "قیمت فروش واحد")

    labor_cost = hours * wage_rate
    overhead_cost = hours * overhead_rate + other_overhead

    total_cost = material + labor_cost + overhead_cost
    unit_cost = total_cost / quantity

    total_sales = selling_price * quantity
    total_profit = total_sales - total_cost

    return {
        "order_no": order_no,
        "product": product,
        "quantity": float(quantity),
        "material_cost": float(material),
        "labor_hours": float(hours),
        "wage_rate": float(wage_rate),
        "labor_cost": float(labor_cost),
        "overhead_rate": float(overhead_rate),
        "other_overhead": float(other_overhead),
        "overhead_cost": float(overhead_cost),
        "total_cost": float(total_cost),
        "unit_cost": float(unit_cost),
        "selling_price": float(selling_price),
        "total_sales": float(total_sales),
        "total_profit": float(total_profit),
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }


# ============================================================
# محاسبات هزینه‌یابی مرحله‌ای - میانگین موزون
# ============================================================

def calculate_process(values):

    batch_no = values["batch_no"].strip()
    product = values["product"].strip()

    if not batch_no or not product:
        raise ValueError("شماره دوره و نام محصول الزامی است.")

    beginning_units = parse_number(
        values["beginning_units"], "موجودی اول دوره"
    )

    started_units = parse_number(
        values["started_units"], "واحدهای شروع‌شده"
    )

    completed_units = parse_number(
        values["completed_units"], "واحدهای تکمیل‌شده"
    )

    ending_units = parse_number(
        values["ending_units"], "موجودی پایان دوره"
    )

    if beginning_units + started_units != completed_units + ending_units:
        raise ValueError(
            "تعداد واحدها تراز نیست.\n\n"
            "موجودی اول دوره + واحدهای شروع‌شده باید برابر باشد با:\n"
            "واحدهای تکمیل‌شده + موجودی پایان دوره."
        )

    beginning_material = parse_number(
        values["beginning_material"], "مواد اول دوره"
    )

    beginning_conversion = parse_number(
        values["beginning_conversion"], "هزینه تبدیل اول دوره"
    )

    added_material = parse_number(
        values["added_material"], "مواد اضافه‌شده"
    )

    added_conversion = parse_number(
        values["added_conversion"], "هزینه تبدیل دوره"
    )

    material_pct = parse_number(
        values["material_pct"], "درصد تکمیل مواد"
    )

    conversion_pct = parse_number(
        values["conversion_pct"], "درصد تکمیل تبدیل"
    )

    if material_pct > 100 or conversion_pct > 100:
        raise ValueError("درصد تکمیل نمی‌تواند بیشتر از ۱۰۰ باشد.")

    total_material = beginning_material + added_material
    total_conversion = beginning_conversion + added_conversion
    total_cost = total_material + total_conversion

    material_eu = completed_units + (
        ending_units * material_pct / Decimal("100")
    )

    conversion_eu = completed_units + (
        ending_units * conversion_pct / Decimal("100")
    )

    if material_eu <= 0 or conversion_eu <= 0:
        raise ValueError("واحدهای معادل باید بیشتر از صفر باشند.")

    material_cost_per_eu = total_material / material_eu
    conversion_cost_per_eu = total_conversion / conversion_eu

    completed_cost = completed_units * (
        material_cost_per_eu + conversion_cost_per_eu
    )

    ending_wip_cost = (
        ending_units * material_pct / Decimal("100")
        * material_cost_per_eu
        +
        ending_units * conversion_pct / Decimal("100")
        * conversion_cost_per_eu
    )

    cost_per_completed_unit = (
        completed_cost / completed_units
        if completed_units > 0 else Decimal("0")
    )

    # کنترل تخصیص کل هزینه‌ها
    difference = total_cost - completed_cost - ending_wip_cost

    if abs(difference) > Decimal("0.01"):
        raise ValueError(
            "کنترل تخصیص هزینه‌ها با اختلاف مواجه شد. "
            "اطلاعات ورودی را بررسی کنید."
        )

    return {
        "batch_no": batch_no,
        "product": product,
        "beginning_units": float(beginning_units),
        "started_units": float(started_units),
        "completed_units": float(completed_units),
        "ending_units": float(ending_units),
        "beginning_material_cost": float(beginning_material),
        "beginning_conversion_cost": float(beginning_conversion),
        "added_material_cost": float(added_material),
        "added_conversion_cost": float(added_conversion),
        "material_completion": float(material_pct),
        "conversion_completion": float(conversion_pct),
        "material_eu": float(material_eu),
        "conversion_eu": float(conversion_eu),
        "material_cost_per_eu": float(material_cost_per_eu),
        "conversion_cost_per_eu": float(conversion_cost_per_eu),
        "completed_cost": float(completed_cost),
        "ending_wip_cost": float(ending_wip_cost),
        "total_cost": float(total_cost),
        "cost_per_completed_unit": float(cost_per_completed_unit),
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }


# ============================================================
# رابط گرافیکی
# ============================================================

class CostProApp:

    def __init__(self, root):

        self.root = root
        self.root.title("COSTPRO | حسابداری صنعتی")
        self.root.geometry("1250x820")
        self.root.minsize(1050, 700)
        self.root.configure(bg=BG)

        self.db = CostDatabase()

        self.job_entries = {}
        self.process_entries = {}

        self._style()
        self._build()

        self.refresh_dashboard()
        self.refresh_jobs()
        self.refresh_processes()

    def _style(self):

        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "Treeview",
            background=PANEL,
            foreground=TEXT,
            fieldbackground=PANEL,
            rowheight=32,
            font=FONT,
            borderwidth=0
        )

        style.configure(
            "Treeview.Heading",
            background=PANEL2,
            foreground=TEXT,
            font=FONT_BOLD,
            padding=8
        )

        style.map(
            "Treeview",
            background=[("selected", ACCENT)],
            foreground=[("selected", "white")]
        )

        style.configure(
            "TNotebook",
            background=BG,
            borderwidth=0
        )

        style.configure(
            "TNotebook.Tab",
            background=PANEL2,
            foreground=TEXT,
            padding=(18, 11),
            font=FONT_BOLD
        )

        style.map(
            "TNotebook.Tab",
            background=[("selected", ACCENT)],
            foreground=[("selected", "white")]
        )

    def button(self, parent, text, command, primary=False):

        return tk.Button(
            parent,
            text=text,
            command=command,
            bg=ACCENT if primary else PANEL2,
            fg="white",
            activebackground="#8279f0",
            activeforeground="white",
            relief="flat",
            bd=0,
            padx=15,
            pady=9,
            cursor="hand2",
            font=FONT_BOLD
        )

    def _build(self):

        header = tk.Frame(self.root, bg="#172554", height=100)
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text="COSTPRO",
            bg="#172554",
            fg="white",
            font=("Segoe UI", 25, "bold")
        ).pack(anchor="w", padx=25, pady=(15, 0))

        tk.Label(
            header,
            text="INDUSTRIAL COST ACCOUNTING SYSTEM",
            bg="#172554",
            fg="#a5b4fc",
            font=("Segoe UI", 9, "bold")
        ).pack(anchor="w", padx=28)

        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(
            fill="both",
            expand=True,
            padx=18,
            pady=15
        )

        self.dashboard_tab = tk.Frame(self.notebook, bg=BG)
        self.job_tab = tk.Frame(self.notebook, bg=BG)
        self.process_tab = tk.Frame(self.notebook, bg=BG)
        self.reports_tab = tk.Frame(self.notebook, bg=BG)

        self.notebook.add(self.dashboard_tab, text="داشبورد")
        self.notebook.add(self.job_tab, text="هزینه‌یابی سفارش کار")
        self.notebook.add(self.process_tab, text="هزینه‌یابی مرحله‌ای")
        self.notebook.add(self.reports_tab, text="گزارش‌ها")

        self._build_dashboard()
        self._build_job_form()
        self._build_process_form()
        self._build_reports()

        footer = tk.Label(
            self.root,
            text="COSTPRO  |  حسابداری صنعتی  |  نسخه 1.0  |  ذخیره‌سازی SQLite",
            bg="#172554",
            fg="#cbd5e1",
            anchor="w",
            padx=18,
            pady=8,
            font=("Segoe UI", 8)
        )
        footer.pack(fill="x", side="bottom")

    # --------------------------------------------------------
    # داشبورد
    # --------------------------------------------------------

    def _build_dashboard(self):

        frame = self.dashboard_tab

        tk.Label(
            frame,
            text="داشبورد مدیریتی",
            bg=BG,
            fg=TEXT,
            font=("Segoe UI", 20, "bold")
        ).pack(anchor="w", padx=20, pady=(20, 5))

        tk.Label(
            frame,
            text="نمای کلی عملکرد و سوابق محاسبات بهای تمام‌شده",
            bg=BG,
            fg=MUTED,
            font=FONT
        ).pack(anchor="w", padx=22, pady=(0, 20))

        cards = tk.Frame(frame, bg=BG)
        cards.pack(fill="x", padx=15)

        self.dashboard_values = {}

        card_specs = [
            ("jobs", "تعداد سفارش‌های ثبت‌شده", ACCENT),
            ("processes", "تعداد دوره‌های مرحله‌ای", GREEN),
            ("cost", "مجموع هزینه سفارش‌ها", "#d9a441"),
            ("profit", "مجموع سود سفارش‌ها", "#42b8d1")
        ]

        for key, label, color in card_specs:

            card = tk.Frame(
                cards,
                bg=PANEL,
                highlightthickness=1,
                highlightbackground=BORDER
            )

            card.pack(
                side="left",
                fill="both",
                expand=True,
                padx=6
            )

            tk.Label(
                card,
                text=label,
                bg=PANEL,
                fg=MUTED,
                font=FONT
            ).pack(anchor="w", padx=15, pady=(18, 8))

            value = tk.Label(
                card,
                text="0",
                bg=PANEL,
                fg=color,
                font=("Segoe UI", 17, "bold")
            )

            value.pack(anchor="w", padx=15, pady=(0, 18))

            self.dashboard_values[key] = value

        info = tk.Frame(
            frame,
            bg=PANEL,
            highlightthickness=1,
            highlightbackground=BORDER
        )

        info.pack(fill="both", expand=True, padx=22, pady=25)

        tk.Label(
            info,
            text="ساختار محاسبات COSTPRO",
            bg=PANEL,
            fg=TEXT,
            font=("Segoe UI", 14, "bold")
        ).pack(anchor="w", padx=20, pady=(20, 12))

        descriptions = [
            "هزینه‌یابی سفارش کار: مواد مستقیم + دستمزد مستقیم + سربار ساخت",
            "سربار سفارش کار: ساعات کار مستقیم × نرخ سربار ساعتی + سایر سربار",
            "هزینه‌یابی مرحله‌ای: روش میانگین موزون و محاسبه واحدهای معادل",
            "تخصیص هزینه: کالای تکمیل‌شده و موجودی کالای در جریان ساخت پایان دوره",
            "تمام مبالغ در نرم‌افزار بر حسب تومان ثبت می‌شوند."
        ]

        for description in descriptions:
            tk.Label(
                info,
                text="•  " + description,
                bg=PANEL,
                fg=MUTED,
                font=FONT
            ).pack(anchor="w", padx=25, pady=7)

        self.button(
            frame,
            "به‌روزرسانی داشبورد",
            self.refresh_dashboard,
            primary=True
        ).pack(anchor="e", padx=22, pady=5)

    def refresh_dashboard(self):

        jobs, processes = self.db.statistics()

        self.dashboard_values["jobs"].config(
            text=str(jobs["count"])
        )

        self.dashboard_values["processes"].config(
            text=str(processes["count"])
        )

        self.dashboard_values["cost"].config(
            text=money(jobs["cost"])
        )

        self.dashboard_values["profit"].config(
            text=money(jobs["profit"])
        )

    # --------------------------------------------------------
    # ابزار ساخت فرم
    # --------------------------------------------------------

    def create_form(self, parent, fields, storage):

        container = tk.Frame(parent, bg=BG)
        container.pack(fill="both", expand=True, padx=20, pady=15)

        tk.Label(
            container,
            text="اطلاعات محاسبات",
            bg=BG,
            fg=TEXT,
            font=("Segoe UI", 17, "bold")
        ).pack(anchor="w", pady=(0, 12))

        form = tk.Frame(container, bg=PANEL)
        form.pack(fill="x")

        for index, (key, label, default) in enumerate(fields):

            row = index // 2
            column = index % 2

            cell = tk.Frame(form, bg=PANEL)
            cell.grid(
                row=row,
                column=column,
                sticky="ew",
                padx=15,
                pady=9
            )

            tk.Label(
                cell,
                text=label,
                bg=PANEL,
                fg=MUTED,
                font=FONT
            ).pack(anchor="w", pady=(0, 5))

            entry = tk.Entry(
                cell,
                bg=PANEL2,
                fg=TEXT,
                insertbackground="white",
                relief="flat",
                font=FONT,
                justify="right"
            )

            entry.insert(0, str(default))
            entry.pack(fill="x", ipady=8)

            storage[key] = entry

        form.grid_columnconfigure(0, weight=1)
        form.grid_columnconfigure(1, weight=1)

        return container

    def read_entries(self, entries):

        return {
            key: entry.get()
            for key, entry in entries.items()
        }

    def clear_entries(self, entries):

        for entry in entries.values():
            entry.delete(0, tk.END)

    # --------------------------------------------------------
    # فرم سفارش کار
    # --------------------------------------------------------

    def _build_job_form(self):

        fields = [
            ("order_no", "شماره سفارش", "JOB-1001"),
            ("product", "نام محصول", "محصول نمونه"),
            ("quantity", "تعداد محصول سالم تولیدشده", "1000"),
            ("material", "هزینه مواد مستقیم (تومان)", "80000000"),
            ("hours", "ساعات کار مستقیم", "500"),
            ("wage_rate", "نرخ دستمزد هر ساعت (تومان)", "60000"),
            ("overhead_rate", "نرخ سربار هر ساعت (تومان)", "20000"),
            ("other_overhead", "سایر سربار ساخت (تومان)", "10000000"),
            ("selling_price", "قیمت فروش هر واحد (تومان)", "160000")
        ]

        container = self.create_form(
            self.job_tab,
            fields,
            self.job_entries
        )

        actions = tk.Frame(container, bg=BG)
        actions.pack(fill="x", pady=15)

        self.button(
            actions,
            "محاسبه و ثبت سفارش",
            self.save_job,
            primary=True
        ).pack(side="right", padx=5)

        self.button(
            actions,
            "پاک کردن فرم",
            lambda: self.clear_entries(self.job_entries)
        ).pack(side="right", padx=5)

        tk.Label(
            container,
            text=(
                "فرمول: مواد مستقیم + دستمزد مستقیم + سربار ساخت. "
                "سربار بر اساس ساعات کار و نرخ سربار محاسبه می‌شود."
            ),
            bg=BG,
            fg=MUTED,
            font=FONT
        ).pack(anchor="w", pady=8)

        self.job_result = tk.Label(
            container,
            text="نتیجه محاسبه پس از ثبت نمایش داده می‌شود.",
            bg=PANEL,
            fg=GREEN,
            font=("Segoe UI", 12, "bold"),
            padx=15,
            pady=15,
            anchor="w"
        )

        self.job_result.pack(fill="x", pady=10)

    def save_job(self):

        try:

            data = calculate_job(
                self.read_entries(self.job_entries)
            )

            self.db.save_job(data)

            self.job_result.config(
                text=(
                    f"کل هزینه تولید: {money(data['total_cost'])}\n"
                    f"بهای تمام‌شده هر واحد: {money(data['unit_cost'])}\n"
                    f"کل فروش: {money(data['total_sales'])}\n"
                    f"سود یا زیان سفارش: {money(data['total_profit'])}"
                )
            )

            self.refresh_jobs()
            self.refresh_dashboard()

            messagebox.showinfo(
                "COSTPRO",
                "محاسبات سفارش کار با موفقیت ذخیره شد."
            )

        except Exception as error:

            messagebox.showerror("خطای محاسبات", str(error))

    # --------------------------------------------------------
    # فرم هزینه‌یابی مرحله‌ای
    # --------------------------------------------------------

    def _build_process_form(self):

        fields = [
            ("batch_no", "شماره دوره یا بچ تولید", "BATCH-1001"),
            ("product", "نام محصول", "محصول نمونه"),
            ("beginning_units", "واحدهای در جریان ساخت اول دوره", "100"),
            ("started_units", "واحدهای شروع‌شده طی دوره", "900"),
            ("completed_units", "واحدهای تکمیل‌شده", "800"),
            ("ending_units", "واحدهای در جریان ساخت پایان دوره", "200"),
            ("beginning_material", "هزینه مواد اول دوره (تومان)", "5000000"),
            ("beginning_conversion", "هزینه تبدیل اول دوره (تومان)", "2000000"),
            ("added_material", "مواد اضافه‌شده طی دوره (تومان)", "45000000"),
            ("added_conversion", "هزینه تبدیل دوره (تومان)", "18000000"),
            ("material_pct", "درصد تکمیل مواد پایان دوره", "100"),
            ("conversion_pct", "درصد تکمیل تبدیل پایان دوره", "50")
        ]

        container = self.create_form(
            self.process_tab,
            fields,
            self.process_entries
        )

        actions = tk.Frame(container, bg=BG)
        actions.pack(fill="x", pady=15)

        self.button(
            actions,
            "محاسبه و ثبت دوره",
            self.save_process,
            primary=True
        ).pack(side="right", padx=5)

        self.button(
            actions,
            "پاک کردن فرم",
            lambda: self.clear_entries(self.process_entries)
        ).pack(side="right", padx=5)

        tk.Label(
            container,
            text=(
                "روش میانگین موزون: واحدهای معادل مواد و تبدیل "
                "جداگانه محاسبه و هزینه‌ها به محصول تکمیل‌شده و WIP تخصیص داده می‌شوند."
            ),
            bg=BG,
            fg=MUTED,
            font=FONT
        ).pack(anchor="w", pady=8)

        self.process_result = tk.Label(
            container,
            text="نتیجه محاسبه پس از ثبت نمایش داده می‌شود.",
            bg=PANEL,
            fg=GREEN,
            font=("Segoe UI", 11, "bold"),
            padx=15,
            pady=15,
            anchor="w"
        )

        self.process_result.pack(fill="x", pady=10)

    def save_process(self):

        try:

            data = calculate_process(
                self.read_entries(self.process_entries)
            )

            self.db.save_process(data)

            self.process_result.config(
                text=(
                    f"واحد معادل مواد: {number(data['material_eu'])}\n"
                    f"واحد معادل تبدیل: {number(data['conversion_eu'])}\n"
                    f"هزینه هر واحد معادل مواد: {money(data['material_cost_per_eu'])}\n"
                    f"هزینه هر واحد معادل تبدیل: {money(data['conversion_cost_per_eu'])}\n"
                    f"بهای کالای تکمیل‌شده: {money(data['completed_cost'])}\n"
                    f"بهای موجودی پایان دوره: {money(data['ending_wip_cost'])}\n"
                    f"بهای هر واحد تکمیل‌شده: {money(data['cost_per_completed_unit'])}"
                )
            )

            self.refresh_processes()
            self.refresh_dashboard()

            messagebox.showinfo(
                "COSTPRO",
                "محاسبات مرحله‌ای با موفقیت ذخیره شد."
            )

        except Exception as error:

            messagebox.showerror("خطای محاسبات", str(error))

    # --------------------------------------------------------
    # گزارش‌ها
    # --------------------------------------------------------

    def _build_reports(self):

        frame = self.reports_tab

        tk.Label(
            frame,
            text="مرکز گزارش‌های مالی و صنعتی",
            bg=BG,
            fg=TEXT,
            font=("Segoe UI", 18, "bold")
        ).pack(anchor="w", padx=20, pady=(18, 12))

        buttons = tk.Frame(frame, bg=BG)
        buttons.pack(fill="x", padx=15, pady=5)

        self.button(
            buttons,
            "گزارش سفارش کار",
            self.refresh_jobs,
            primary=True
        ).pack(side="left", padx=4)

        self.button(
            buttons,
            "گزارش مرحله‌ای",
            self.refresh_processes
        ).pack(side="left", padx=4)

        self.button(
            buttons,
            "خروجی CSV",
            self.export_csv
        ).pack(side="right", padx=4)

        self.button(
            buttons,
            "گزارش چاپی / PDF",
            self.export_html
        ).pack(side="right", padx=4)

        self.report_notebook = ttk.Notebook(frame)
        self.report_notebook.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=12
        )

        job_frame = tk.Frame(self.report_notebook, bg=BG)
        process_frame = tk.Frame(self.report_notebook, bg=BG)

        self.report_notebook.add(job_frame, text="سوابق سفارش کار")
        self.report_notebook.add(process_frame, text="سوابق مرحله‌ای")

        self.job_tree = self.make_tree(
            job_frame,
            [
                ("id", "شناسه", 55),
                ("order_no", "شماره سفارش", 120),
                ("product", "محصول", 150),
                ("quantity", "تعداد", 90),
                ("total_cost", "کل هزینه", 150),
                ("unit_cost", "هزینه هر واحد", 150),
                ("total_profit", "سود / زیان", 150),
                ("created_at", "تاریخ ثبت", 150)
            ]
        )

        self.process_tree = self.make_tree(
            process_frame,
            [
                ("id", "شناسه", 55),
                ("batch_no", "شماره دوره", 120),
                ("product", "محصول", 150),
                ("completed_units", "تکمیل‌شده", 100),
                ("ending_units", "پایان دوره", 100),
                ("total_cost", "کل هزینه", 150),
                ("completed_cost", "هزینه تکمیل‌شده", 150),
                ("ending_wip_cost", "هزینه WIP", 150)
            ]
        )

        delete_frame = tk.Frame(frame, bg=BG)
        delete_frame.pack(fill="x", padx=15, pady=(0, 12))

        self.button(
            delete_frame,
            "حذف رکورد انتخاب‌شده",
            self.delete_selected,
        ).pack(side="right")

        self.status = tk.StringVar(value="آماده")
        tk.Label(
            frame,
            textvariable=self.status,
            bg=BG,
            fg=MUTED,
            anchor="w"
        ).pack(fill="x", padx=20, pady=(0, 5))

    def make_tree(self, parent, columns):

        keys = [item[0] for item in columns]

        tree = ttk.Treeview(
            parent,
            columns=keys,
            show="headings",
            selectmode="browse"
        )

        for key, title, width in columns:

            tree.heading(key, text=title)

            tree.column(
                key,
                width=width,
                minwidth=60,
                anchor="center"
            )

        scrollbar = ttk.Scrollbar(
            parent,
            orient="vertical",
            command=tree.yview
        )

        tree.configure(yscrollcommand=scrollbar.set)

        tree.pack(side="left", fill="both", expand=True, padx=(5, 0), pady=5)
        scrollbar.pack(side="right", fill="y", padx=(0, 5), pady=5)

        return tree

    def refresh_jobs(self):

        for item in self.job_tree.get_children():
            self.job_tree.delete(item)

        for row in self.db.jobs():

            self.job_tree.insert(
                "",
                "end",
                iid=str(row["id"]),
                values=(
                    row["id"],
                    row["order_no"],
                    row["product"],
                    number(row["quantity"]),
                    money(row["total_cost"]),
                    money(row["unit_cost"]),
                    money(row["total_profit"]),
                    row["created_at"]
                )
            )

        self.status.set("سوابق سفارش کار به‌روزرسانی شد.")

    def refresh_processes(self):

        for item in self.process_tree.get_children():
            self.process_tree.delete(item)

        for row in self.db.processes():

            self.process_tree.insert(
                "",
                "end",
                iid=str(row["id"]),
                values=(
                    row["id"],
                    row["batch_no"],
                    row["product"],
                    number(row["completed_units"]),
                    number(row["ending_units"]),
                    money(row["total_cost"]),
                    money(row["completed_cost"]),
                    money(row["ending_wip_cost"])
                )
            )

        self.status.set("سوابق هزینه‌یابی مرحله‌ای به‌روزرسانی شد.")

    # --------------------------------------------------------
    # حذف رکورد
    # --------------------------------------------------------

    def delete_selected(self):

        selected_tab = self.report_notebook.index(
            self.report_notebook.select()
        )

        if selected_tab == 0:
            tree = self.job_tree
            delete_function = self.db.delete_job
            label = "سفارش کار"
        else:
            tree = self.process_tree
            delete_function = self.db.delete_process
            label = "دوره مرحله‌ای"

        selection = tree.selection()

        if not selection:
            messagebox.showwarning(
                "COSTPRO",
                "ابتدا یک رکورد را انتخاب کنید."
            )
            return

        record_id = int(selection[0])

        if messagebox.askyesno(
            "تأیید حذف",
            f"آیا از حذف این رکورد {label} مطمئن هستید؟"
        ):

            delete_function(record_id)

            self.refresh_jobs()
            self.refresh_processes()
            self.refresh_dashboard()

            self.status.set("رکورد حذف شد.")

    # --------------------------------------------------------
    # خروجی CSV
    # --------------------------------------------------------

    def export_csv(self):

        selected_tab = self.report_notebook.index(
            self.report_notebook.select()
        )

        if selected_tab == 0:

            rows = self.db.jobs()
            filename = "costpro_job_costs.csv"

            headers = [
                "شناسه",
                "شماره سفارش",
                "محصول",
                "تعداد",
                "مواد مستقیم",
                "دستمزد",
                "سربار",
                "کل هزینه",
                "بهای هر واحد",
                "قیمت فروش",
                "کل فروش",
                "سود یا زیان",
                "تاریخ ثبت"
            ]

            keys = [
                "id", "order_no", "product", "quantity",
                "material_cost", "labor_cost", "overhead_cost",
                "total_cost", "unit_cost", "selling_price",
                "total_sales", "total_profit", "created_at"
            ]

        else:

            rows = self.db.processes()
            filename = "costpro_process_costs.csv"

            headers = [
                "شناسه",
                "شماره دوره",
                "محصول",
                "واحد تکمیل‌شده",
                "واحد پایان دوره",
                "واحد معادل مواد",
                "واحد معادل تبدیل",
                "کل هزینه",
                "هزینه محصول تکمیل‌شده",
                "هزینه WIP",
                "هزینه هر واحد تکمیل‌شده",
                "تاریخ ثبت"
            ]

            keys = [
                "id", "batch_no", "product",
                "completed_units", "ending_units",
                "material_eu", "conversion_eu",
                "total_cost", "completed_cost",
                "ending_wip_cost", "cost_per_completed_unit",
                "created_at"
            ]

        if not rows:
            messagebox.showwarning(
                "COSTPRO",
                "رکوردی برای خروجی گرفتن وجود ندارد."
            )
            return

        path = filedialog.asksaveasfilename(
            title="ذخیره گزارش CSV",
            initialfile=filename,
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv")]
        )

        if not path:
            return

        try:

            with open(
                path,
                "w",
                newline="",
                encoding="utf-8-sig"
            ) as file:

                writer = csv.writer(file)
                writer.writerow(headers)

                for row in rows:
                    writer.writerow([row[key] for key in keys])

            messagebox.showinfo(
                "COSTPRO",
                "فایل CSV با موفقیت ذخیره شد."
            )

        except OSError as error:

            messagebox.showerror("خطای ذخیره فایل", str(error))

    # --------------------------------------------------------
    # گزارش HTML قابل چاپ و تبدیل به PDF
    # --------------------------------------------------------

    def export_html(self):

        jobs = self.db.jobs()
        processes = self.db.processes()

        if not jobs and not processes:
            messagebox.showwarning(
                "COSTPRO",
                "برای تهیه گزارش ابتدا اطلاعاتی ثبت کنید."
            )
            return

        path = filedialog.asksaveasfilename(
            title="ذخیره گزارش مدیریتی",
            initialfile="costpro_report.html",
            defaultextension=".html",
            filetypes=[("HTML files", "*.html")]
        )

        if not path:
            return

        job_rows = ""

        for row in jobs:
            job_rows += f"""
            <tr>
                <td>{html.escape(str(row['order_no']))}</td>
                <td>{html.escape(str(row['product']))}</td>
                <td>{row['quantity']:,.2f}</td>
                <td>{row['material_cost']:,.0f}</td>
                <td>{row['labor_cost']:,.0f}</td>
                <td>{row['overhead_cost']:,.0f}</td>
                <td>{row['total_cost']:,.0f}</td>
                <td>{row['unit_cost']:,.0f}</td>
                <td>{row['total_profit']:,.0f}</td>
            </tr>
            """

        process_rows = ""

        for row in processes:
            process_rows += f"""
            <tr>
                <td>{html.escape(str(row['batch_no']))}</td>
                <td>{html.escape(str(row['product']))}</td>
                <td>{row['completed_units']:,.2f}</td>
                <td>{row['ending_units']:,.2f}</td>
                <td>{row['material_eu']:,.2f}</td>
                <td>{row['conversion_eu']:,.2f}</td>
                <td>{row['total_cost']:,.0f}</td>
                <td>{row['completed_cost']:,.0f}</td>
                <td>{row['ending_wip_cost']:,.0f}</td>
            </tr>
            """

        report = f"""<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head>
<meta charset="UTF-8">
<title>COSTPRO - گزارش حسابداری صنعتی</title>
<style>
body {{
    font-family: Tahoma, Arial, sans-serif;
    background: #f3f5fa;
    color: #172033;
    padding: 28px;
}}
header {{
    background: #172554;
    color: white;
    padding: 25px;
    border-radius: 12px;
}}
h1 {{ margin: 0 0 8px; }}
h2 {{ color: #243b69; margin-top: 35px; }}
p {{ line-height: 1.8; }}
table {{
    width: 100%;
    border-collapse: collapse;
    background: white;
    margin-top: 15px;
    font-size: 12px;
}}
th, td {{
    border: 1px solid #dce2ed;
    padding: 10px 7px;
    text-align: center;
}}
th {{
    background: #e8edfa;
    color: #172554;
}}
tr:nth-child(even) {{ background: #f8faff; }}
.note {{
    background: white;
    border-right: 4px solid #6c63e8;
    padding: 15px;
    margin-top: 25px;
    line-height: 2;
}}
@media print {{
    body {{ background: white; padding: 0; }}
    header {{ print-color-adjust: exact; }}
    table {{ page-break-inside: auto; }}
    tr {{ page-break-inside: avoid; }}
}}
</style>
</head>
<body>
<header>
<h1>COSTPRO</h1>
<div>گزارش حسابداری صنعتی و بهای تمام‌شده</div>
<div>تاریخ تهیه گزارش: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}</div>
</header>

<h2>۱. گزارش هزینه‌یابی سفارش کار</h2>
<table>
<thead>
<tr>
<th>سفارش</th><th>محصول</th><th>تعداد</th>
<th>مواد</th><th>دستمزد</th><th>سربار</th>
<th>کل هزینه</th><th>هزینه واحد</th><th>سود/زیان</th>
</tr>
</thead>
<tbody>{job_rows}</tbody>
</table>

<h2>۲. گزارش هزینه‌یابی مرحله‌ای - میانگین موزون</h2>
<table>
<thead>
<tr>
<th>دوره</th><th>محصول</th><th>تکمیل‌شده</th>
<th>پایان دوره</th><th>EU مواد</th><th>EU تبدیل</th>
<th>کل هزینه</th><th>هزینه تکمیل‌شده</th><th>هزینه WIP</th>
</tr>
</thead>
<tbody>{process_rows}</tbody>
</table>

<div class="note">
<strong>توضیحات:</strong><br>
هزینه‌یابی سفارش کار بر اساس مواد مستقیم، دستمزد مستقیم و سربار ساخت محاسبه شده است.<br>
هزینه‌یابی مرحله‌ای بر مبنای روش میانگین موزون و واحدهای معادل مواد و تبدیل انجام شده است.<br>
تمام مبالغ به تومان هستند.
</div>
</body>
</html>
"""

        try:

            Path(path).write_text(report, encoding="utf-8")

            webbrowser.open(Path(path).resolve().as_uri())

            messagebox.showinfo(
                "گزارش آماده است",
                "گزارش HTML ساخته و در مرورگر باز شد.\n\n"
                "برای دریافت PDF، در مرورگر Ctrl+P را بزنید "
                "و گزینه Save as PDF را انتخاب کنید."
            )

        except OSError as error:

            messagebox.showerror("خطای گزارش", str(error))


# ============================================================
# اجرای برنامه
# ============================================================

def main():

    root = tk.Tk()

    CostProApp(root)

    root.mainloop()


if __name__ == "__main__":
    main()
