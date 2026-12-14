import os
import sys
import json
import time
import shutil
import hashlib
import platform
import socket
import subprocess
import threading
from pathlib import Path
from datetime import datetime
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

APP = "NEXUS"
HOME_DATA = Path.home() / ".nexus"
LOG = HOME_DATA / "activity.log"
SETTINGS = HOME_DATA / "settings.json"

C = {
    "bg": "#10141d", "panel": "#191f2b", "panel2": "#222c3b",
    "text": "#edf2f7", "muted": "#9aa8ba", "accent": "#56b6c2",
    "green": "#62c58b", "line": "#303b4d"
}


def size_text(value):
    value = float(value)
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if value < 1024 or unit == "TB":
            return f"{value:.1f} {unit}"
        value /= 1024


def memory_info():
    if sys.platform.startswith("win"):
        try:
            import ctypes

            class Mem(ctypes.Structure):
                _fields_ = [
                    ("length", ctypes.c_ulong), ("load", ctypes.c_ulong),
                    ("total", ctypes.c_ulonglong), ("available", ctypes.c_ulonglong),
                    ("page_total", ctypes.c_ulonglong), ("page_free", ctypes.c_ulonglong),
                    ("virtual_total", ctypes.c_ulonglong), ("virtual_free", ctypes.c_ulonglong),
                    ("extended", ctypes.c_ulonglong)
                ]

            m = Mem()
            m.length = ctypes.sizeof(m)
            if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)):
                return m.total, m.available
        except Exception:
            pass
    if Path("/proc/meminfo").exists():
        try:
            data = {}
            for line in Path("/proc/meminfo").read_text().splitlines():
                key, value = line.split(":", 1)
                data[key] = int(value.strip().split()[0]) * 1024
            return data.get("MemTotal"), data.get("MemAvailable", data.get("MemFree"))
        except Exception:
            pass
    return None, None


def cpu_percent():
    if sys.platform.startswith("win"):
        try:
            import ctypes

            class FT(ctypes.Structure):
                _fields_ = [("low", ctypes.c_ulong), ("high", ctypes.c_ulong)]

            idle, kernel, user = FT(), FT(), FT()
            fn = ctypes.windll.kernel32.GetSystemTimes

            def snap():
                if not fn(ctypes.byref(idle), ctypes.byref(kernel), ctypes.byref(user)):
                    return None
                conv = lambda x: (x.high << 32) | x.low
                return conv(idle), conv(kernel), conv(user)

            a = snap()
            time.sleep(.12)
            b = snap()
            if not a or not b:
                return None
            total = sum(b) - sum(a)
            return max(0, min(100, 100 * (1 - (b[0] - a[0]) / total))) if total else 0
        except Exception:
            return None
    if Path("/proc/stat").exists():
        try:
            def snap():
                nums = [int(x) for x in Path("/proc/stat").read_text().splitlines()[0].split()[1:]]
                return sum(nums), nums[3] + (nums[4] if len(nums) > 4 else 0)
            a = snap()
            time.sleep(.12)
            b = snap()
            total = b[0] - a[0]
            return max(0, min(100, 100 * (1 - (b[1] - a[1]) / total))) if total else 0
        except Exception:
            return None
    return None


def disks():
    mounts = []
    if os.name == "nt":
        mounts = [f"{x}:\\" for x in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"]
    else:
        mounts = ["/"]
        try:
            for line in Path("/proc/mounts").read_text().splitlines():
                parts = line.split()
                if len(parts) > 1 and parts[1].startswith(("/media/", "/mnt/", "/run/media/")):
                    mounts.append(parts[1].replace("\\040", " "))
        except OSError:
            pass
    result, seen = [], set()
    for mount in mounts:
        if mount in seen or not os.path.exists(mount):
            continue
        seen.add(mount)
        try:
            u = shutil.disk_usage(mount)
            result.append((mount, u.total, u.used, u.free))
        except OSError:
            pass
    return result


class Nexus:
    def __init__(self, root):
        self.root = root
        root.title("NEXUS | Smart Computer Control Center")
        root.geometry("1120x760")
        root.minsize(920, 620)
        root.configure(bg=C["bg"])
        HOME_DATA.mkdir(exist_ok=True)
        self.search_cancel = False
        self.monitor_on = True
        self.style()
        self.interface()
        self.log("NEXUS started.")
        self.refresh_disks()
        self.monitor()
        root.protocol("WM_DELETE_WINDOW", self.close)

    def style(self):
        s = ttk.Style()
        try:
            s.theme_use("clam")
        except tk.TclError:
            pass
        s.configure("Treeview", background=C["panel"], foreground=C["text"],
                    fieldbackground=C["panel"], rowheight=27, borderwidth=0)
        s.configure("Treeview.Heading", background=C["panel2"],
                    foreground=C["text"], relief="flat")
        s.map("Treeview", background=[("selected", "#287d88")])
        s.configure("TProgressbar", troughcolor=C["panel2"],
                    background=C["accent"], bordercolor=C["panel2"])

    def button(self, parent, text, command, secondary=False):
        return tk.Button(parent, text=text, command=command, relief="flat",
            bg=C["panel2"] if secondary else "#287d88", fg="white",
            activebackground=C["accent"], activeforeground="white",
            padx=13, pady=8, cursor="hand2", font=("Segoe UI", 9, "bold"))

    def title(self, parent, text, note=""):
        tk.Label(parent, text=text, bg=C["bg"], fg=C["text"],
                 font=("Segoe UI", 17, "bold")).pack(anchor="w", pady=(15, 2))
        if note:
            tk.Label(parent, text=note, bg=C["bg"], fg=C["muted"],
                     font=("Segoe UI", 9)).pack(anchor="w", pady=(0, 12))

    def entry(self, parent, label, var, width=30, row=0, col=0):
        box = tk.Frame(parent, bg=C["panel"])
        box.grid(row=row, column=col, sticky="w", padx=(0, 10), pady=5)
        tk.Label(box, text=label, bg=C["panel"], fg=C["muted"],
                 font=("Segoe UI", 8, "bold")).pack(anchor="w")
        tk.Entry(box, textvariable=var, width=width, bg=C["panel2"], fg=C["text"],
                 insertbackground=C["text"], relief="flat").pack(anchor="w", ipady=6, pady=3)

    def interface(self):
        head = tk.Frame(self.root, bg=C["bg"])
        head.pack(fill="x", padx=22, pady=15)
        tk.Label(head, text="NEXUS", bg=C["bg"], fg=C["accent"],
                 font=("Segoe UI", 25, "bold")).pack(side="left")
        tk.Label(head, text="  SMART COMPUTER CONTROL CENTER", bg=C["bg"],
                 fg=C["muted"], font=("Segoe UI", 9, "bold")).pack(side="left", pady=12)
        self.clock = tk.Label(head, bg=C["bg"], fg=C["muted"])
        self.clock.pack(side="right", pady=12)
        self.tick_clock()

        self.status = tk.StringVar(value="Ready")
        tk.Label(self.root, textvariable=self.status, bg=C["panel"],
                 fg=C["muted"], anchor="w", padx=12, pady=7).pack(side="bottom", fill="x")

        tabs = ttk.Notebook(self.root)
        tabs.pack(fill="both", expand=True, padx=20, pady=(0, 14))
        self.dashboard = tk.Frame(tabs, bg=C["bg"])
        self.files = tk.Frame(tabs, bg=C["bg"])
        self.dupes = tk.Frame(tabs, bg=C["bg"])
        self.backups = tk.Frame(tabs, bg=C["bg"])
        self.logs = tk.Frame(tabs, bg=C["bg"])
        for frame, label in [(self.dashboard, "Overview"), (self.files, "File Search"),
                             (self.dupes, "Duplicates"), (self.backups, "Backup"),
                             (self.logs, "Activity Log")]:
            tabs.add(frame, text=f"  {label}  ")
        self.dashboard_ui()
        self.files_ui()
        self.dupes_ui()
        self.backup_ui()
        self.logs_ui()

    def dashboard_ui(self):
        self.title(self.dashboard, "System overview",
                   "Live CPU and memory monitoring with hardware and storage information.")
        cards = tk.Frame(self.dashboard, bg=C["bg"])
        cards.pack(fill="x")
        self.cpu_value, self.ram_value, self.disk_value = [], [], []
        for i, (name, value, sub) in enumerate([
            ("PROCESSOR", "—", "Current usage"),
            ("MEMORY", "—", "RAM usage"),
            ("PRIMARY DISK", "—", "Disk usage")
        ]):
            box = tk.Frame(cards, bg=C["panel"], padx=15, pady=13)
            box.grid(row=0, column=i, sticky="nsew", padx=5, pady=5)
            cards.grid_columnconfigure(i, weight=1)
            tk.Label(box, text=name, bg=C["panel"], fg=C["muted"]).pack(anchor="w")
            v = tk.Label(box, text=value, bg=C["panel"], fg=C["text"],
                         font=("Segoe UI", 22, "bold"))
            v.pack(anchor="w")
            tk.Label(box, text=sub, bg=C["panel"], fg=C["muted"]).pack(anchor="w")
            [self.cpu_value, self.ram_value, self.disk_value][i].append(v)

        self.title(self.dashboard, "Resource activity")
        meter = tk.Frame(self.dashboard, bg=C["panel"], padx=15, pady=12)
        meter.pack(fill="x")
        self.bars = {}
        self.meter_labels = {}
        for name in ("CPU", "RAM"):
            row = tk.Frame(meter, bg=C["panel"])
            row.pack(fill="x", pady=6)
            tk.Label(row, text=name, width=8, bg=C["panel"], fg=C["text"]).pack(side="left")
            bar = ttk.Progressbar(row, maximum=100)
            bar.pack(side="left", fill="x", expand=True, padx=8)
            label = tk.Label(row, text="—", width=10, bg=C["panel"], fg=C["muted"])
            label.pack(side="right")
            self.bars[name], self.meter_labels[name] = bar, label

        self.title(self.dashboard, "Computer information")
        info = tk.Frame(self.dashboard, bg=C["panel"], padx=15, pady=12)
        info.pack(fill="both", expand=True)
        details = [
            ("Computer", socket.gethostname()),
            ("Operating system", platform.platform()),
            ("Architecture", platform.machine()),
            ("Processor", platform.processor() or "Not reported"),
            ("Logical CPU cores", str(os.cpu_count() or "Unknown")),
            ("Python version", platform.python_version()),
        ]
        for label, value in details:
            row = tk.Frame(info, bg=C["panel"])
            row.pack(fill="x", pady=3)
            tk.Label(row, text=label, width=21, anchor="w", bg=C["panel"],
                     fg=C["muted"]).pack(side="left")
            tk.Label(row, text=value, anchor="w", bg=C["panel"],
                     fg=C["text"]).pack(side="left")
        self.disk_details = tk.Label(info, text="", justify="left", anchor="w",
                                     bg=C["panel"], fg=C["muted"])
        self.disk_details.pack(fill="x", pady=(10, 0))

    def refresh_disks(self):
        found = disks()
        if found:
            mount, total, used, free = found[0]
            percent = used / total * 100 if total else 0
            self.disk_value[0].config(text=f"{percent:.1f}%")
            lines = [f"{m}: {size_text(u)} used / {size_text(t)} total — {size_text(f)} free"
                     for m, t, u, f in found[:6]]
            self.disk_details.config(text="\n".join(lines))
        else:
            self.disk_value[0].config(text="N/A")
            self.disk_details.config(text="Disk information unavailable.")

    def monitor(self):
        if not self.monitor_on:
            return
        threading.Thread(target=self.monitor_worker, daemon=True).start()
        self.root.after(2500, self.monitor)

    def monitor_worker(self):
        cpu = cpu_percent()
        total, available = memory_info()
        def update():
            if cpu is not None:
                self.cpu_value[0].config(text=f"{cpu:.1f}%")
                self.bars["CPU"]["value"] = cpu
                self.meter_labels["CPU"].config(text=f"{cpu:.1f}%")
            if total and available is not None and total:
                used = total - available
                pct = used / total * 100
                self.ram_value[0].config(text=f"{pct:.1f}%")
                self.bars["RAM"]["value"] = pct
                self.meter_labels["RAM"].config(text=f"{pct:.1f}%")
                self.ram_value[0].master.winfo_children()[-1].config(
                    text=f"{size_text(used)} used / {size_text(total)}")
        try:
            self.root.after(0, update)
        except tk.TclError:
            pass

    def tick_clock(self):
        self.clock.config(text=datetime.now().strftime("%d %b %Y  |  %H:%M:%S"))
        self.root.after(1000, self.tick_clock)

    # File search
    def files_ui(self):
        self.title(self.files, "Advanced file search",
                   "Search folders recursively using filename, extension, and optional size limits.")
        p = tk.Frame(self.files, bg=C["panel"], padx=12, pady=10)
        p.pack(fill="x")
        self.folder = tk.StringVar(value=str(Path.home()))
        self.name = tk.StringVar()
        self.ext = tk.StringVar()
        self.min_mb = tk.StringVar()
        self.max_mb = tk.StringVar()
        self.entry(p, "Folder", self.folder, 55, 0, 0)
        self.button(p, "Browse", self.pick_folder).grid(row=0, column=2, padx=5)
        self.entry(p, "Name contains", self.name, 22, 1, 0)
        self.entry(p, "Extension (e.g. .pdf)", self.ext, 22, 1, 1)
        self.entry(p, "Minimum MB", self.min_mb, 12, 2, 0)
        self.entry(p, "Maximum MB", self.max_mb, 12, 2, 1)
        self.button(p, "Search", self.search).grid(row=3, column=0, sticky="w", pady=7)
        self.button(p, "Cancel", self.cancel_search, True).grid(row=3, column=1, sticky="w", pady=7)

        frame = tk.Frame(self.files, bg=C["panel"])
        frame.pack(fill="both", expand=True, pady=10)
        cols = ("name", "folder", "size", "modified")
        self.tree = ttk.Treeview(frame, columns=cols, show="headings")
        for col, label, width in [
            ("name", "File name", 220), ("folder", "Location", 390),
            ("size", "Size", 100), ("modified", "Modified", 145)
        ]:
            self.tree.heading(col, text=label)
            self.tree.column(col, width=width, anchor="w")
        scroll = ttk.Scrollbar(frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        self.tree.pack(side="left", fill="both", expand=True, padx=7, pady=7)
        scroll.pack(side="right", fill="y")
        self.tree.bind("<Double-1>", self.open_file)
        foot = tk.Frame(self.files, bg=C["bg"])
        foot.pack(fill="x")
        self.search_info = tk.StringVar(value="No search performed.")
        tk.Label(foot, textvariable=self.search_info, bg=C["bg"], fg=C["muted"]).pack(side="left")
        self.button(foot, "Open selected", self.open_file).pack(side="right", padx=4)
        self.button(foot, "Show folder", self.show_folder, True).pack(side="right", padx=4)

    def pick_folder(self):
        folder = filedialog.askdirectory()
        if folder:
            self.folder.set(folder)

    def search(self):
        folder = self.folder.get().strip()
        if not os.path.isdir(folder):
            messagebox.showerror("Folder error", "Choose an existing folder.")
            return
        try:
            low = float(self.min_mb.get()) * 1048576 if self.min_mb.get().strip() else None
            high = float(self.max_mb.get()) * 1048576 if self.max_mb.get().strip() else None
            if (low is not None and low < 0) or (high is not None and high < 0) or (
                low is not None and high is not None and low > high
            ):
                raise ValueError
        except ValueError:
            messagebox.showerror("Size error", "Enter valid non-negative size limits.")
            return
        self.cancel_search()
        self.search_cancel = False
        for item in self.tree.get_children():
            self.tree.delete(item)
        self.search_info.set("Searching…")
        args = (folder, self.name.get().casefold().strip(),
                self.ext.get().casefold().strip(), low, high)
        threading.Thread(target=self.search_worker, args=args, daemon=True).start()
        self.log(f"File search started: {folder}")

    def search_worker(self, folder, name, ext, low, high):
        count = errors = 0
        for current, dirs, files in os.walk(folder):
            if self.search_cancel:
                break
            for filename in files:
                if self.search_cancel:
                    break
                if name and name not in filename.casefold():
                    continue
                if ext and not filename.casefold().endswith(ext):
                    continue
                path = os.path.join(current, filename)
                try:
                    stat = os.stat(path)
                    if low is not None and stat.st_size < low:
                        continue
                    if high is not None and stat.st_size > high:
                        continue
                    values = (filename, current, size_text(stat.st_size),
                              datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M"))
                    self.root.after(0, lambda p=path, v=values: self.tree.insert("", "end", iid=p, values=v))
                    count += 1
                except OSError:
                    errors += 1
        msg = f"{'Cancelled' if self.search_cancel else 'Done'} — {count} result(s), {errors} inaccessible."
        self.root.after(0, lambda: self.search_info.set(msg))
        self.root.after(0, lambda: self.status.set(msg))

    def cancel_search(self):
        self.search_cancel = True

    def selected_path(self):
        selected = self.tree.selection()
        return selected[0] if selected else None

    def open_path(self, path):
        try:
            if os.name == "nt":
                os.startfile(path)
            elif sys.platform == "darwin":
                subprocess.Popen(["open", path])
            else:
                subprocess.Popen(["xdg-open", path])
        except Exception as exc:
            messagebox.showerror("Open error", str(exc))

    def open_file(self, event=None):
        path = self.selected_path()
        if path:
            self.open_path(path)
            self.log(f"Opened: {path}")

    def show_folder(self):
        path = self.selected_path()
        if path:
            self.open_path(os.path.dirname(path))

    # Duplicate finder
    def dupes_ui(self):
        self.title(self.dupes, "Duplicate file finder",
                   "Identifies identical file contents with SHA-256. No files are removed or changed.")
        p = tk.Frame(self.dupes, bg=C["panel"], padx=12, pady=12)
        p.pack(fill="x")
        self.dup_folder = tk.StringVar(value=str(Path.home()))
        self.entry(p, "Folder to scan", self.dup_folder, 65, 0, 0)
        self.button(p, "Browse", self.pick_dup_folder).grid(row=0, column=2, padx=5)
        self.button(p, "Find duplicates", self.find_duplicates).grid(row=1, column=0, sticky="w", pady=7)
        self.dup_status = tk.StringVar(value="Choose a folder and start a scan.")
        tk.Label(p, textvariable=self.dup_status, bg=C["panel"], fg=C["muted"]).grid(
            row=2, column=0, columnspan=3, sticky="w")
        self.dup_text = tk.Text(self.dupes, bg=C["panel"], fg=C["text"], relief="flat",
                                wrap="word", font=("Consolas", 9), padx=12, pady=12)
        self.dup_text.pack(fill="both", expand=True, pady=10)
        self.dup_text.insert("end", "Duplicate scan results will appear here.")

    def pick_dup_folder(self):
        folder = filedialog.askdirectory()
        if folder:
            self.dup_folder.set(folder)

    @staticmethod
    def file_hash(path):
        digest = hashlib.sha256()
        with open(path, "rb") as handle:
            for chunk in iter(lambda: handle.read(1024 * 1024), b""):
                digest.update(chunk)
        return digest.hexdigest()

    def find_duplicates(self):
        folder = self.dup_folder.get().strip()
        if not os.path.isdir(folder):
            messagebox.showerror("Folder error", "Choose an existing folder.")
            return
        self.dup_status.set("Scanning…")
        self.dup_text.delete("1.0", "end")
        threading.Thread(target=self.duplicate_worker, args=(folder,), daemon=True).start()
        self.log(f"Duplicate scan started: {folder}")

    def duplicate_worker(self, folder):
        by_size, errors, scanned = {}, 0, 0
        for current, dirs, files in os.walk(folder):
            for name in files:
                path = os.path.join(current, name)
                try:
                    size = os.path.getsize(path)
                    if size:
                        by_size.setdefault(size, []).append(path)
                    scanned += 1
                except OSError:
                    errors += 1
        by_hash = {}
        for paths in by_size.values():
            if len(paths) < 2:
                continue
            for path in paths:
                try:
                    by_hash.setdefault(self.file_hash(path), []).append(path)
                except OSError:
                    errors += 1
        groups = [(h, paths) for h, paths in by_hash.items() if len(paths) > 1]
        wasted = 0
        lines = [f"NEXUS DUPLICATE REPORT — {datetime.now():%Y-%m-%d %H:%M:%S}",
                 f"Folder: {folder}", f"Files inspected: {scanned}",
                 f"Inaccessible files: {errors}", f"Duplicate groups: {len(groups)}", ""]
        for index, (digest, paths) in enumerate(groups, 1):
            try:
                size = os.path.getsize(paths[0])
            except OSError:
                size = 0
            wasted += size * (len(paths) - 1)
            lines.append(f"GROUP {index} — {size_text(size)} each")
            lines.append(f"SHA-256: {digest}")
            lines.extend(f"  {path}" for path in paths)
            lines.append("")
        lines += [f"Potential duplicate space: {size_text(wasted)}",
                  "Safety: no files were deleted or modified."]
        report = "\n".join(lines)
        def finish():
            self.dup_text.delete("1.0", "end")
            self.dup_text.insert("1.0", report)
            self.dup_status.set(f"Completed — {scanned} files, {len(groups)} duplicate group(s).")
            self.status.set("Duplicate scan completed.")
            self.log(f"Duplicate scan completed: {len(groups)} duplicate groups.")
        self.root.after(0, finish)

    # Backup
    def backup_ui(self):
        self.title(self.backups, "Safe folder backup",
                   "Copies a folder into a timestamped backup directory. Original files remain untouched.")
        p = tk.Frame(self.backups, bg=C["panel"], padx=14, pady=14)
        p.pack(fill="x")
        self.source = tk.StringVar()
        self.destination = tk.StringVar(value=str(Path.home() / "NEXUS_Backups"))
        self.entry(p, "Source folder", self.source, 62, 0, 0)
        self.button(p, "Browse", self.pick_source).grid(row=0, column=2, padx=5)
        self.entry(p, "Destination folder", self.destination, 62, 1, 0)
        self.button(p, "Browse", self.pick_destination).grid(row=1, column=2, padx=5)
        self.backup_bar = ttk.Progressbar(p, mode="indeterminate")
        self.backup_bar.grid(row=2, column=0, columnspan=3, sticky="ew", pady=12)
        self.backup_status = tk.StringVar(value="Ready.")
        tk.Label(p, textvariable=self.backup_status, bg=C["panel"], fg=C["muted"]).grid(
            row=3, column=0, columnspan=3, sticky="w")
        self.button(p, "Start backup", self.start_backup).grid(row=4, column=0, sticky="w", pady=12)
        tk.Label(self.backups, text=(
            "Backup safety\n\n• Copies files and preserves modification times where possible.\n"
            "• Never deletes or alters source files.\n• Skips inaccessible files and reports errors.\n"
            "• Ensure the destination has sufficient free space."
        ), bg=C["bg"], fg=C["muted"], justify="left", anchor="nw",
        font=("Segoe UI", 10)).pack(fill="both", expand=True, padx=5, pady=18)

    def pick_source(self):
        value = filedialog.askdirectory()
        if value:
            self.source.set(value)

    def pick_destination(self):
        value = filedialog.askdirectory()
        if value:
            self.destination.set(value)

    def start_backup(self):
        src, dest = self.source.get().strip(), self.destination.get().strip()
        if not os.path.isdir(src) or not dest:
            messagebox.showerror("Backup settings", "Choose a valid source and destination.")
            return
        try:
            if os.path.commonpath([os.path.realpath(src), os.path.realpath(dest)]) == os.path.realpath(src):
                messagebox.showerror("Unsafe destination", "Destination cannot be inside the source folder.")
                return
        except ValueError:
            pass
        self.backup_bar.start(10)
        self.backup_status.set("Backup in progress…")
        threading.Thread(target=self.backup_worker, args=(src, dest), daemon=True).start()
        self.log(f"Backup started: {src} -> {dest}")

    def backup_worker(self, src, dest):
        target = os.path.join(dest, "NEXUS_Backup_" + datetime.now().strftime("%Y%m%d_%H%M%S"))
        copied, errors = 0, []
        try:
            os.makedirs(target, exist_ok=False)
            for current, dirs, files in os.walk(src):
                relative = os.path.relpath(current, src)
                out_dir = target if relative == "." else os.path.join(target, relative)
                os.makedirs(out_dir, exist_ok=True)
                for name in files:
                    try:
                        shutil.copy2(os.path.join(current, name), os.path.join(out_dir, name))
                        copied += 1
                    except OSError as exc:
                        errors.append(f"{name}: {exc}")
            report = f"Backup finished.\nLocation: {target}\nCopied: {copied}\nErrors: {len(errors)}"
            if errors:
                report += "\n\nFirst errors:\n" + "\n".join(errors[:8])
            self.root.after(0, lambda: self.backup_finished(report, copied, len(errors), target))
        except Exception as exc:
            self.root.after(0, lambda: self.backup_finished(f"Backup failed: {exc}", copied, len(errors) + 1, ""))

    def backup_finished(self, report, copied, errors, target):
        self.backup_bar.stop()
        self.backup_status.set(f"Finished — {copied} copied, {errors} error(s).")
        self.status.set("Backup finished.")
        self.log(f"Backup finished: {copied} copied, {errors} errors. {target}")
        messagebox.showinfo("NEXUS backup report", report)

    # Logs and report
    def logs_ui(self):
        self.title(self.logs, "Activity history", "Local log of important actions performed by NEXUS.")
        self.log_box = tk.Text(self.logs, bg=C["panel"], fg=C["text"], relief="flat",
                               wrap="word", font=("Consolas", 9), padx=12, pady=12)
        self.log_box.pack(fill="both", expand=True)
        row = tk.Frame(self.logs, bg=C["bg"])
        row.pack(fill="x", pady=8)
        self.button(row, "Refresh", self.load_log).pack(side="left", padx=4)
        self.button(row, "Export system report", self.export_report).pack(side="left", padx=4)
        self.button(row, "Clear log", self.clear_log, True).pack(side="right", padx=4)
        self.load_log()

    def log(self, text):
        HOME_DATA.mkdir(exist_ok=True)
        line = f"[{datetime.now():%Y-%m-%d %H:%M:%S}] {text}\n"
        try:
            with open(LOG, "a", encoding="utf-8") as handle:
                handle.write(line)
        except OSError:
            pass
        if hasattr(self, "log_box"):
            self.log_box.insert("end", line)
            self.log_box.see("end")

    def load_log(self):
        try:
            content = LOG.read_text(encoding="utf-8")
        except OSError:
            content = "No activity recorded yet."
        self.log_box.delete("1.0", "end")
        self.log_box.insert("1.0", content)

    def clear_log(self):
        if messagebox.askyesno("Clear log", "Clear the NEXUS activity history?"):
            try:
                LOG.write_text("", encoding="utf-8")
                self.load_log()
                self.log("Activity log cleared.")
            except OSError as exc:
                messagebox.showerror("Error", str(exc))

    def export_report(self):
        path = filedialog.asksaveasfilename(defaultextension=".txt",
            filetypes=[("Text report", "*.txt"), ("All files", "*.*")])
        if not path:
            return
        total, available = memory_info()
        lines = [
            "NEXUS SYSTEM REPORT", "=" * 55,
            f"Generated: {datetime.now():%Y-%m-%d %H:%M:%S}",
            f"Computer: {socket.gethostname()}",
            f"OS: {platform.platform()}",
            f"Architecture: {platform.machine()}",
            f"Processor: {platform.processor() or 'Unknown'}",
            f"CPU cores: {os.cpu_count() or 'Unknown'}",
            f"Python: {platform.python_version()}",
        ]
        if total and available is not None:
            lines += [f"RAM total: {size_text(total)}", f"RAM available: {size_text(available)}"]
        lines += ["", "DISKS"]
        for mount, size, used, free in disks():
            lines.append(f"{mount}: {size_text(used)} used / {size_text(size)} total / {size_text(free)} free")
        lines += ["", "ACTIVITY LOG", "-" * 55]
        try:
            lines.append(LOG.read_text(encoding="utf-8"))
        except OSError:
            lines.append("No activity.")
        try:
            Path(path).write_text("\n".join(lines), encoding="utf-8")
            self.log(f"System report exported: {path}")
            messagebox.showinfo("Export complete", f"Report saved to:\n{path}")
        except OSError as exc:
            messagebox.showerror("Export failed", str(exc))

    def close(self):
        self.monitor_on = False
        self.log("NEXUS closed.")
        self.root.destroy()


if __name__ == "__main__":
    window = tk.Tk()
    app = Nexus(window)
    window.mainloop()
