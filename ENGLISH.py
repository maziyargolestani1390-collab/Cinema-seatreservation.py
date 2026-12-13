import tkinter as tk
from tkinter import ttk, messagebox
import json
import random
import time
import re
from pathlib import Path
DATA_FILE = Path.home() / ".lingua_lab_ultimate.json"
WORD_BANK = [
    ("actually", "در واقع", "Actually, I agree with you."),
    ("probably", "احتمالاً", "I'll probably call you tonight."),
    ("especially", "به‌خصوص", "I especially like this place."),
    ("usually", "معمولاً", "I usually wake up early."),
    ("already", "قبلاً / همین حالا", "I've already finished it."),
    ("still", "هنوز", "Are you still working?"),
    ("instead", "در عوض", "Let's walk instead."),
    ("enough", "کافی", "That's good enough for me."),
    ("almost", "تقریباً", "I'm almost ready."),
    ("quite", "نسبتاً / کاملاً", "It's quite interesting."),
    ("probably", "احتمالاً", "She'll probably come later."),
    ("exactly", "دقیقاً", "That's exactly what I mean."),
    ("really", "واقعاً", "I really appreciate it."),
    ("maybe", "شاید", "Maybe we can meet tomorrow."),
    ("perhaps", "شاید", "Perhaps you're right."),
    ("however", "با این حال", "However, we need more time."),
    ("agree", "موافق بودن", "I completely agree with you."),
    ("disagree", "مخالف بودن", "I respectfully disagree."),
    ("mean", "منظور داشتن", "What do you mean?"),
    ("explain", "توضیح دادن", "Could you explain that again?"),
    ("suggest", "پیشنهاد دادن", "What do you suggest?"),
    ("prefer", "ترجیح دادن", "I prefer tea to coffee."),
    ("mention", "اشاره کردن", "He mentioned your name."),
    ("wonder", "تعجب / کنجکاو بودن", "I was wondering if you could help me."),
    ("realize", "متوجه شدن", "I didn't realize that."),
    ("suppose", "فرض کردن", "I suppose you're right."),
    ("promise", "قول دادن", "I promise I'll be there."),
    ("decide", "تصمیم گرفتن", "We need to decide today."),
    ("expect", "انتظار داشتن", "What do you expect?"),
    ("consider", "در نظر گرفتن", "I'll consider your idea."),
    ("avoid", "اجتناب کردن", "Try to avoid distractions."),
    ("manage", "از عهده برآمدن", "I managed to finish it."),
    ("notice", "متوجه شدن", "Did you notice that?"),
    ("recommend", "توصیه کردن", "I highly recommend this book."),
    ("relationship", "رابطه", "Communication is important in every relationship."),
    ("neighbor", "همسایه", "My neighbor is very friendly."),
    ("colleague", "همکار", "I'll ask my colleague."),
    ("customer", "مشتری", "The customer needs help."),
    ("guest", "مهمان", "We have a guest tonight."),
    ("habit", "عادت", "Reading is a useful habit."),
    ("choice", "انتخاب", "It's your choice."),
    ("decision", "تصمیم", "That was a difficult decision."),
    ("reason", "دلیل", "What's the reason?"),
    ("experience", "تجربه", "It was a great experience."),
    ("opinion", "نظر", "What's your opinion?"),
    ("advice", "توصیه", "Can I give you some advice?"),
    ("conversation", "مکالمه", "We had a long conversation."),
    ("confidence", "اعتماد به نفس", "Practice builds confidence."),
    ("mistake", "اشتباه", "Don't be afraid of making mistakes."),
    ("airport", "فرودگاه", "Where is the airport?"),
    ("luggage", "چمدان / بار", "Where can I collect my luggage?"),
    ("departure", "حرکت / عزیمت", "The departure time has changed."),
    ("arrival", "ورود", "What time is the arrival?"),
    ("reservation", "رزرو", "I have a reservation."),
    ("available", "در دسترس", "Is this room available?"),
    ("direction", "مسیر / جهت", "Could you give me directions?"),
    ("destination", "مقصد", "What's your final destination?"),
    ("ticket", "بلیط", "I'd like to buy a ticket."),
    ("platform", "سکو / پلتفرم", "Which platform should I use?"),
    ("luggage", "بار / چمدان", "My luggage is missing."),
    ("passport", "گذرنامه", "May I see your passport?"),
    ("project", "پروژه", "The project is almost finished."),
    ("deadline", "مهلت نهایی", "We have a tight deadline."),
    ("meeting", "جلسه", "The meeting starts at nine."),
    ("schedule", "برنامه زمانی", "I'll check my schedule."),
    ("task", "وظیفه", "I need to finish this task."),
    ("skill", "مهارت", "Communication is an important skill."),
    ("career", "مسیر شغلی", "I'm thinking about my career."),
    ("interview", "مصاحبه", "I have a job interview tomorrow."),
    ("salary", "حقوق", "We discussed the salary."),
    ("professional", "حرفه‌ای", "She is very professional."),
    ("solution", "راه‌حل", "Let's find a solution."),
    ("problem", "مشکل", "We have a small problem."),
    ("deadline", "ضرب‌العجل / مهلت", "Can we meet the deadline?"),
    ("significant", "قابل توجه / مهم", "There has been a significant change."),
    ("efficient", "کارآمد", "We need a more efficient system."),
    ("reliable", "قابل اعتماد", "He's reliable and honest."),
    ("essential", "ضروری", "Practice is essential."),
    ("accurate", "دقیق", "Please give me accurate information."),
    ("flexible", "انعطاف‌پذیر", "My schedule is flexible."),
    ("appropriate", "مناسب", "That's an appropriate response."),
    ("complex", "پیچیده", "It's a complex issue."),
    ("specific", "مشخص", "Can you be more specific?"),
    ("obvious", "واضح", "The answer seems obvious."),
    ("potential", "بالقوه", "This has great potential."),
    ("effective", "موثر", "It's an effective method."),
    ("confident", "با اعتماد به نفس", "Try to sound confident."),
    ("independent", "مستقل", "She is an independent learner."),
    ("responsibility", "مسئولیت", "It's my responsibility."),
    ("opportunity", "فرصت", "Don't miss this opportunity."),
    ("achievement", "دستاورد", "That's a great achievement."),
    ("perspective", "دیدگاه", "I understand your perspective."),
    ("environment", "محیط", "A quiet environment helps me study."),
    ("convenient", "مناسب / راحت", "Is this time convenient for you?"),
    ("reasonable", "منطقی", "That sounds reasonable."),
    ("particularly", "به‌طور خاص", "I'm particularly interested in this."),
    ("consequently", "در نتیجه", "Consequently, we changed the plan."),
    ("nevertheless", "با این وجود", "Nevertheless, we continued."),
    ("approximately", "تقریباً", "It takes approximately an hour."),
    ("negotiate", "مذاکره کردن", "We need to negotiate the price."),
    ("persuade", "متقاعد کردن", "He persuaded me to try it."),
    ("maintain", "حفظ کردن", "It's important to maintain quality."),
    ("require", "نیاز داشتن", "This job requires experience."),
    ("achieve", "دستیابی پیدا کردن", "You can achieve your goals."),
]
PHRASES = [
    ("How's it going?", "اوضاع چطوره؟", "How's it going? I haven't seen you in ages."),
    ("What have you been up to?", "این اواخر مشغول چه کاری بودی؟", "What have you been up to lately?"),
    ("That makes sense.", "منطقیه / قابل درکه.", "That makes sense. Thanks for explaining."),
    ("I see what you mean.", "منظورت را متوجه می‌شوم.", "I see what you mean, but I have another idea."),
    ("It depends.", "بستگی دارد.", "It depends on the situation."),
    ("As far as I know.", "تا جایی که می‌دانم.", "As far as I know, he's still there."),
    ("To be honest.", "راستش را بخواهی.", "To be honest, I don't really like it."),
    ("In my opinion.", "به نظر من.", "In my opinion, this is the best option."),
    ("I'd rather...", "ترجیح می‌دهم...", "I'd rather stay home tonight."),
    ("Why don't we...?", "چرا ... نکنیم؟", "Why don't we meet tomorrow?"),
    ("Sounds good.", "خوبه / عالیه.", "Sounds good. Let's do it."),
    ("No worries.", "اشکالی نداره.", "No worries. Take your time."),
    ("Take your time.", "عجله نکن.", "Take your time. There's no rush."),
    ("Let me think.", "بگذار فکر کنم.", "Let me think about it."),
    ("That's a good point.", "نکته خوبی است.", "That's a good point. I hadn't considered that."),
    ("Could you say that again?", "می‌شود دوباره بگویید؟", "Sorry, could you say that again?"),
    ("What do you mean by that?", "منظورتان از آن چیست؟", "What do you mean by that?"),
    ("I'm not sure.", "مطمئن نیستم.", "I'm not sure, but I'll check."),
    ("It sounds like...", "به نظر می‌رسد...", "It sounds like a good plan."),
    ("I'm looking forward to it.", "مشتاقانه منتظرش هستم.", "I'm looking forward to the trip."),
    ("Long time no see!", "خیلی وقته ندیدمت!", "Hey! Long time no see!"),
    ("Have a great day.", "روز خوبی داشته باشی.", "Thanks for your help. Have a great day."),
    ("I appreciate it.", "قدردانم.", "I really appreciate it."),
    ("Could you help me?", "می‌توانید کمکم کنید؟", "Excuse me, could you help me?"),
    ("That's exactly what I needed.", "دقیقاً همان چیزی بود که نیاز داشتم.", "Thanks! That's exactly what I needed."),
]
GRAMMAR = [
    ("Present Simple", "برای عادت‌ها و واقعیت‌ها", "I work every day. / She works every day."),
    ("Present Continuous", "برای کاری که الان در حال انجام است", "I am studying now."),
    ("Past Simple", "برای اتفاق تمام‌شده در گذشته", "I visited London last year."),
    ("Past Continuous", "برای کاری که در زمان مشخصی در گذشته در جریان بود", "I was studying at 8 p.m."),
    ("Present Perfect", "برای تجربه یا اتفاق مرتبط با حال", "I have finished my work."),
    ("Present Perfect Continuous", "برای فعالیتی که از گذشته تا حال ادامه داشته", "I have been learning English for two years."),
    ("Past Perfect", "برای اتفاقی که قبل از اتفاق دیگری در گذشته رخ داده", "I had left before he arrived."),
    ("Future with will", "برای تصمیم، پیش‌بینی یا قول", "I'll call you later."),
    ("Be going to", "برای قصد یا برنامه", "I'm going to study tonight."),
    ("Modal verbs", "توانایی، اجازه، احتمال، ضرورت", "You should practice every day."),
    ("Comparatives", "مقایسه دو چیز", "This book is easier than that one."),
    ("Conditionals", "شرط‌ها و نتایج", "If I have time, I'll call you."),
    ("Passive voice", "وقتی تمرکز روی عمل یا نتیجه است", "The email was sent yesterday."),
    ("Reported speech", "نقل قول غیرمستقیم", "She said she was busy."),
    ("Relative clauses", "توضیح بیشتر درباره اسم", "The man who called you is here."),
    ("Gerunds & infinitives", "کاربرد فعل با -ing یا to", "I enjoy reading. / I want to learn."),
    ("Articles", "a / an / the", "I saw a dog. The dog was friendly."),
    ("Prepositions", "حروف اضافه مکان، زمان و رابطه", "I'm interested in technology."),
    ("Question forms", "ساخت سوال صحیح", "Where do you live?"),
    ("Indirect questions", "سوال مؤدبانه", "Could you tell me where he is?"),
]

TOPICS = {
    "Daily Life": [
        "Describe your typical day.",
        "Talk about what you usually do on weekends.",
        "Describe your morning routine.",
        "Talk about a habit you want to change.",
    ],
    "Travel": [
        "Describe your dream trip.",
        "Imagine you are checking into a hotel.",
        "Ask for directions in a new city.",
        "Talk about a memorable journey.",
    ],
    "Work & Study": [
        "Describe what you are studying or working on.",
        "Talk about your ideal job.",
        "Explain a difficult project you completed.",
        "Describe an important skill you want to learn.",
    ],
    "Opinions": [
        "What makes someone successful?",
        "Is technology making life better?",
        "What is the best way to learn a language?",
        "Is it better to work alone or in a team?",
    ],
    "Social": [
        "Introduce yourself to a new person.",
        "Describe your ideal friend.",
        "Talk about a memorable conversation.",
        "Invite a friend to an activity.",
    ],
}
def normalize_text(text):
    text = text.lower().strip()
    text = re.sub(r"[^\w\s']", "", text)
    return re.sub(r"\s+", " ", text)
class LinguaLabUltimate:
    def __init__(self, root):
        self.root = root
        self.root.title("LINGUA LAB ULTIMATE")
        self.root.geometry("1240x800")
        self.root.minsize(1050, 720)
        self.theme_name = "dark"
        self.themes = self.make_themes()
        self.data = self.load()
        self.words = self.data["words"]
        self.stats = self.data["stats"]
        self.settings = self.data["settings"]
        self.current = None
        self.quiz_correct = None
        self.quiz_locked = False
        self.practice_word = None
        self.practice_started = 0
        self.timer_job = None
        self.session_words = 0
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *_: self.filter_words())
        self.build_shell()
        self.apply_theme()
        self.show_dashboard()
        self.root.protocol("WM_DELETE_WINDOW", self.close)
    def make_themes(self):
        return {
            "dark": {
                "bg": "#060a11", "panel": "#0d1420", "panel2": "#111b2b",
                "line": "#20324a", "text": "#f2f7ff", "muted": "#8193aa",
                "accent": "#40c4f3", "green": "#35d394", "red": "#ef6374",
                "gold": "#e7bd58", "input": "#0a111d", "hover": "#17283d"
            },
            "light": {
                "bg": "#eef3f8", "panel": "#ffffff", "panel2": "#f4f7fb",
                "line": "#d5e0eb", "text": "#142033", "muted": "#607187",
                "accent": "#087db8", "green": "#078a59", "red": "#c73d50",
                "gold": "#9b6c00", "input": "#f7f9fc", "hover": "#e4edf6"
            }
        }
    def load(self):
        default = {
            "words": [
                {"en": e, "fa": f, "example": x, "mastery": 0}
                for e, f, x in WORD_BANK
            ],
            "phrases": [
                {"en": e, "fa": f, "example": x, "mastery": 0}
                for e, f, x in PHRASES
            ],
            "stats": {
                "answered": 0, "correct": 0, "xp": 0,
                "streak": 0, "best_streak": 0,
                "sessions": 0, "learned": 0
            },
            "settings": {"level": "All", "daily_goal": 20}
        }
        try:
            if DATA_FILE.exists():
                loaded = json.loads(DATA_FILE.read_text(encoding="utf-8"))
                if isinstance(loaded, dict):
                    for key in ("words", "phrases", "stats", "settings"):
                        if key in loaded:
                            default[key] = loaded[key]
        except (OSError, ValueError, TypeError):
            pass
        existing = {w.get("en", "").lower() for w in default["words"]}
        for e, f, x in WORD_BANK:
            if e.lower() not in existing:
                default["words"].append(
                    {"en": e, "fa": f, "example": x, "mastery": 0}
                )
        existing_phrases = {p.get("en", "").lower() for p in default["phrases"]}
        for e, f, x in PHRASES:
            if e.lower() not in existing_phrases:
                default["phrases"].append(
                    {"en": e, "fa": f, "example": x, "mastery": 0}
                )
        return default
    def save(self):
        self.data["words"] = self.words
        self.data["stats"] = self.stats
        self.data["settings"] = self.settings
        try:
            DATA_FILE.write_text(
                json.dumps(self.data, ensure_ascii=False, indent=2),
                encoding="utf-8"
            )
        except OSError:
            pass
    def build_shell(self):
        self.header = tk.Frame(self.root, height=82)
        self.header.pack(fill="x")
        self.header.pack_propagate(False)
        brand = tk.Frame(self.header)
        brand.pack(side="left", padx=26)
        self.logo = tk.Label(
            brand, text="LL", font=("Segoe UI", 20, "bold")
        )
        self.logo.pack(side="left", padx=(0, 10))
        title_box = tk.Frame(brand)
        title_box.pack(side="left")
        tk.Label(
            title_box, text="LINGUA LAB", font=("Segoe UI", 22, "bold")
        ).pack(anchor="w")
        tk.Label(
            title_box, text="ULTIMATE ENGLISH STUDIO",
            font=("Segoe UI", 8, "bold")
        ).pack(anchor="w")

        self.xp_label = tk.Label(
            self.header, text="", font=("Segoe UI", 10, "bold")
        )
        self.xp_label.pack(side="right", padx=(10, 8))

        self.theme_button = tk.Button(
            self.header, text="☾", command=self.toggle_theme,
            relief="flat", bd=0, padx=12, pady=8,
            font=("Segoe UI", 13, "bold"), cursor="hand2"
        )
        self.theme_button.pack(side="right", padx=10)
        body = tk.Frame(self.root)
        body.pack(fill="both", expand=True)
        self.sidebar = tk.Frame(body, width=215)
        self.sidebar.pack(side="left", fill="y", padx=(0, 12))
        self.sidebar.pack_propagate(False)
        tk.Label(
            self.sidebar, text="LEARNING CENTER",
            font=("Segoe UI", 8, "bold")
        ).pack(anchor="w", padx=20, pady=(25, 12))
        self.nav_button("  Dashboard", self.show_dashboard)
        self.nav_button("  Flashcards", self.show_flashcards)
        self.nav_button("  Smart Quiz", self.show_quiz)
        self.nav_button("  Speaking Prep", self.show_speaking)
        self.nav_button("  Vocabulary", self.show_vocabulary)
        self.nav_button("  Phrases", self.show_phrases)
        self.nav_button("A  Grammar", self.show_grammar)
        self.nav_button("  Progress", self.show_progress)
        self.content = tk.Frame(body)
        self.content.pack(side="left", fill="both", expand=True, padx=(0, 25))
        self.status_var = tk.StringVar(value="READY")
        self.status = tk.Label(
            self.root, textvariable=self.status_var,
            anchor="w", padx=18, pady=7,
            font=("Segoe UI", 9)
        )
        self.status.pack(fill="x", side="bottom")
    def nav_button(self, text, command):
        b = tk.Button(
            self.sidebar, text=text, command=command,
            anchor="w", relief="flat", bd=0, padx=18, pady=11,
            font=("Segoe UI", 10, "bold"), cursor="hand2"
        )
        b.pack(fill="x", padx=8, pady=2)
    def apply_theme(self):
        c = self.themes[self.theme_name]
        self.root.configure(bg=c["bg"])
        self._colorize(self.root, c)
        self.refresh_header()
    def _colorize(self, widget, c):
        try:
            if isinstance(widget, (tk.Button, tk.Label, tk.Frame, tk.Canvas)):
                widget.configure(bg=c["panel"] if widget is not self.root else c["bg"])
                if isinstance(widget, (tk.Button, tk.Label)):
                    widget.configure(fg=c["text"])
        except tk.TclError:
            pass
        for child in widget.winfo_children():
            self._colorize(child, c)
    def toggle_theme(self):
        self.theme_name = "light" if self.theme_name == "dark" else "dark"
        self.apply_theme()
        self.show_dashboard()
    def clear(self):
        if self.timer_job:
            self.root.after_cancel(self.timer_job)
            self.timer_job = None
        for w in self.content.winfo_children():
            w.destroy()
    def title(self, heading, subtitle=""):
        c = self.themes[self.theme_name]
        tk.Label(
            self.content, text=heading, bg=c["bg"], fg=c["text"],
            font=("Segoe UI", 25, "bold")
        ).pack(anchor="w", pady=(25, 2))
        if subtitle:
            tk.Label(
                self.content, text=subtitle, bg=c["bg"], fg=c["muted"],
                font=("Segoe UI", 10)
            ).pack(anchor="w", pady=(0, 18))
    def card(self, parent=None):
        c = self.themes[self.theme_name]
        return tk.Frame(
            parent or self.content, bg=c["panel"],
            highlightthickness=1, highlightbackground=c["line"]
        )
    def refresh_header(self):
        if not hasattr(self, "xp_label"):
            return
        c = self.themes[self.theme_name]
        s = self.stats
        self.xp_label.configure(
            text=f"XP {s['xp']}   •   STREAK {s['streak']}",
            bg=c["panel"], fg=c["gold"]
        )
        self.theme_button.configure(
            text="☀" if self.theme_name == "dark" else "☾",
            bg=c["panel"], fg=c["gold"],
            activebackground=c["hover"], activeforeground=c["gold"]
        )
    def show_dashboard(self):
        self.clear()
        c = self.themes[self.theme_name]
        self.title(
            "Build fluent English.",
            "A complete practice studio for vocabulary, grammar, conversation and active recall."
        )
        stats = tk.Frame(self.content, bg=c["bg"])
        stats.pack(fill="x")
        values = [
            ("VOCABULARY", len(self.words), c["accent"]),
            ("ACCURACY", self.accuracy(), c["green"]),
            ("XP", self.stats["xp"], c["gold"]),
            ("BEST STREAK", self.stats["best_streak"], "#a979e8"),
        ]
        for i, (name, val, color) in enumerate(values):
            stats.columnconfigure(i, weight=1)
            box = self.card(stats)
            box.grid(row=0, column=i, sticky="nsew", padx=(0 if i == 0 else 8, 0))
            tk.Label(box, text=name, bg=c["panel"], fg=c["muted"],
                     font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=17, pady=(14, 2))
            tk.Label(box, text=str(val), bg=c["panel"], fg=color,
                     font=("Segoe UI", 21, "bold")).pack(anchor="w", padx=17, pady=(0, 14))
        hero = self.card()
        hero.pack(fill="x", pady=18)
        tk.Label(
            hero, text="TODAY'S FLUENCY MISSION",
            bg=c["panel"], fg=c["accent"],
            font=("Segoe UI", 9, "bold")
        ).pack(anchor="w", padx=22, pady=(20, 5))
        tk.Label(
            hero, text="10 words  →  5 phrases  →  10 quiz questions  →  1 speaking topic",
            bg=c["panel"], fg=c["text"],
            font=("Segoe UI", 15, "bold")
        ).pack(anchor="w", padx=22, pady=4)
        tk.Label(
            hero,
            text="Don't only recognize English. Produce it. Read it aloud, type it, and use it in your own sentences.",
            bg=c["panel"], fg=c["muted"],
            font=("Segoe UI", 10), wraplength=800
        ).pack(anchor="w", padx=22, pady=(2, 17))
        row = tk.Frame(hero, bg=c["panel"])
        row.pack(anchor="w", padx=22, pady=(0, 20))
        self.action(row, "FLASHCARDS", self.show_flashcards, c["accent"])
        self.action(row, "SMART QUIZ", self.show_quiz, c["green"])
        self.action(row, "SPEAKING", self.show_speaking, c["gold"])
        lower = tk.Frame(self.content, bg=c["bg"])
        lower.pack(fill="both", expand=True)
        lower.columnconfigure(0, weight=1)
        lower.columnconfigure(1, weight=1)

        plan = self.card(lower)
        plan.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        tk.Label(plan, text="FLUENCY ROADMAP", bg=c["panel"], fg=c["text"],
                 font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=20, pady=(18, 10))
        for n, text in enumerate([
            "Foundation — everyday words and sentence patterns",
            "Conversation — natural phrases and follow-up questions",
            "Accuracy — grammar and common corrections",
            "Fluency — speaking prompts and active recall",
            "Advanced — precise vocabulary and complex ideas",
        ], 1):
            tk.Label(plan, text=f"{n:02d}   {text}", bg=c["panel"],
                     fg=c["muted"], font=("Segoe UI", 9)).pack(anchor="w", padx=22, pady=5)
        insight = self.card(lower)
        insight.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
        tk.Label(insight, text="QUICK TIP", bg=c["panel"], fg=c["text"],
                 font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=20, pady=(18, 8))
        tip = random.choice([
            "If you don't know a word, explain the idea with simpler words. That's real communication.",
            "Learn phrases, not isolated words: your brain remembers useful chunks faster.",
            "When speaking, don't translate every sentence. Build short English patterns automatically.",
            "A mistake during speaking is useful information. Correct it and immediately say the sentence again.",
        ])
        tk.Label(insight, text=tip, bg=c["panel"], fg=c["muted"],
                 wraplength=420, justify="left", font=("Segoe UI", 10)).pack(
                     anchor="w", padx=22, pady=(0, 18)
                 )
    def action(self, parent, text, command, color):
        c = self.themes[self.theme_name]
        tk.Button(
            parent, text=text, command=command, bg=c["panel2"], fg=color,
            activebackground=c["hover"], activeforeground=color,
            relief="flat", bd=0, padx=20, pady=10,
            font=("Segoe UI", 9, "bold"), cursor="hand2"
        ).pack(side="left", padx=(0, 8))
    def accuracy(self):
        a = self.stats["answered"]
        return "0%" if not a else f"{round(self.stats['correct'] / a * 100)}%"
    def show_flashcards(self):
        self.clear()
        c = self.themes[self.theme_name]
        self.current = random.choice(self.words)
        self.revealed = False
        self.title("Smart Flashcards", "Look → recall → reveal → say the word aloud → continue.")
        card = self.card()
        card.pack(fill="both", expand=True, pady=(0, 18))
        tk.Label(card, text="ENGLISH", bg=c["panel"], fg=c["accent"],
                 font=("Segoe UI", 9, "bold")).pack(pady=(45, 8))
        self.fc_word = tk.Label(card, text=self.current["en"], bg=c["panel"],
                                fg=c["text"], font=("Segoe UI", 40, "bold"))
        self.fc_word.pack(pady=8)
        self.fc_meaning = tk.Label(card, text="••••••••••", bg=c["panel"],
                                   fg=c["gold"], font=("Segoe UI", 18, "bold"))
        self.fc_meaning.pack(pady=10)
        self.fc_example = tk.Label(
            card, text="Reveal the meaning and example.",
            bg=c["panel"], fg=c["muted"], font=("Segoe UI", 11),
            wraplength=760
        )
        self.fc_example.pack(pady=7)
        row = tk.Frame(card, bg=c["panel"])
        row.pack(pady=30)
        self.big_button(row, "REVEAL", self.reveal_card, c["accent"])
        self.big_button(row, "I KNOW IT", self.known_card, c["green"])
        self.big_button(row, "NEXT", self.next_card, c["gold"])
    def reveal_card(self):
        if self.revealed:
            return
        self.revealed = True
        c = self.themes[self.theme_name]
        self.fc_meaning.config(text=self.current["fa"], fg=c["gold"])
        self.fc_example.config(text=f"“{self.current['example']}”")
    def known_card(self):
        self.reveal_card()
        self.current["mastery"] = min(100, self.current.get("mastery", 0) + 10)
        self.stats["learned"] += 1
        self.stats["xp"] += 5
        self.save()
        self.refresh_header()
        self.next_card()
    def next_card(self):
        self.current = random.choice(self.words)
        self.revealed = False
        self.fc_word.config(text=self.current["en"])
        self.fc_meaning.config(text="••••••••••")
        self.fc_example.config(text="Reveal the meaning and example.")
        self.status_var.set("NEW CARD")
    def big_button(self, parent, text, command, color):
        c = self.themes[self.theme_name]
        tk.Button(
            parent, text=text, command=command,
            bg=c["panel2"], fg=color, activebackground=c["hover"],
            activeforeground=color, relief="flat", bd=0,
            padx=24, pady=11, font=("Segoe UI", 10, "bold"),
            cursor="hand2"
        ).pack(side="left", padx=5)
    def show_quiz(self):
        self.clear()
        c = self.themes[self.theme_name]
        self.quiz_locked = False
        self.title("Smart Quiz", "Multiple choice with streaks, XP and instant correction.")

        card = self.card()
        card.pack(fill="both", expand=True, pady=(0, 18))
        self.quiz_word = tk.Label(card, text="", bg=c["panel"], fg=c["text"],
                                  font=("Segoe UI", 38, "bold"))
        self.quiz_word.pack(pady=(45, 8))
        self.quiz_feedback = tk.Label(card, text="Choose the correct meaning.",
                                      bg=c["panel"], fg=c["muted"],
                                      font=("Segoe UI", 11))
        self.quiz_feedback.pack(pady=(0, 18))

        grid = tk.Frame(card, bg=c["panel"])
        grid.pack()
        self.quiz_buttons = []
        for i in range(4):
            b = tk.Button(
                grid, text="", width=31,
                command=lambda i=i: self.answer_quiz(i),
                bg=c["panel2"], fg=c["text"],
                activebackground=c["hover"], relief="flat", bd=0,
                padx=10, pady=13, font=("Segoe UI", 10, "bold"),
                cursor="hand2"
            )
            b.grid(row=i//2, column=i%2, padx=5, pady=5)
            self.quiz_buttons.append(b)

        self.big_button(card, "NEXT QUESTION", self.new_question, c["accent"])
        self.new_question()
    def new_question(self):
        c = self.themes[self.theme_name]
        self.quiz_locked = False
        correct = random.choice(self.words)
        pool = [w for w in self.words if w is not correct]
        if len(pool) < 3:
            return
        choices = [correct] + random.sample(pool, 3)
        random.shuffle(choices)
        self.quiz_correct = choices.index(correct)
        self.quiz_word_data = correct
        self.quiz_word.config(text=correct["en"])
        self.quiz_feedback.config(text="Choose the correct meaning.", fg=c["muted"])
        for i, word in enumerate(choices):
            self.quiz_buttons[i].config(
                text=word["fa"], state="normal",
                bg=c["panel2"], fg=c["text"]
            )
    def answer_quiz(self, index):
        if self.quiz_locked:
            return
        self.quiz_locked = True
        c = self.themes[self.theme_name]
        self.stats["answered"] += 1

        if index == self.quiz_correct:
            self.stats["correct"] += 1
            self.stats["streak"] += 1
            self.stats["best_streak"] = max(
                self.stats["best_streak"], self.stats["streak"]
            )
            self.stats["xp"] += 10
            self.quiz_feedback.config(text="✓ CORRECT   +10 XP", fg=c["green"])
            self.quiz_word_data["mastery"] = min(
                100, self.quiz_word_data.get("mastery", 0) + 8
            )
            self.quiz_buttons[index].config(bg="#174b39" if self.theme_name == "dark" else "#dff5eb",
                                             fg=c["green"])
        else:
            self.stats["streak"] = 0
            self.quiz_feedback.config(
                text=f"✕ Correct: {self.quiz_word_data['fa']}",
                fg=c["red"]
            )
            self.quiz_buttons[index].config(bg="#512532" if self.theme_name == "dark" else "#f9e2e6",
                                             fg=c["red"])
            self.quiz_buttons[self.quiz_correct].config(
                bg="#174b39" if self.theme_name == "dark" else "#dff5eb",
                fg=c["green"]
            )
        self.save()
        self.refresh_header()
    def show_speaking(self):
        self.clear()
        c = self.themes[self.theme_name]
        self.title(
            "Speaking Prep",
            "No speech engine required: prepare ideas, build sentences, and speak aloud."
        )
        top = self.card()
        top.pack(fill="x", pady=(0, 12))
        tk.Label(top, text="TOPIC", bg=c["panel"], fg=c["accent"],
                 font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=20, pady=(16, 4))

        self.topic_label = tk.Label(
            top, text="", bg=c["panel"], fg=c["text"],
            font=("Segoe UI", 18, "bold"), wraplength=780, justify="left"
        )
        self.topic_label.pack(anchor="w", padx=20, pady=5)
        self.topic_category = tk.StringVar(value=list(TOPICS)[0])
        ttk.Combobox(
            top, textvariable=self.topic_category,
            values=list(TOPICS), state="readonly", width=22
        ).pack(anchor="w", padx=20, pady=10)
        self.big_button(top, "NEW TOPIC", self.new_topic, c["gold"])
        body = self.card()
        body.pack(fill="both", expand=True)
        tk.Label(
            body, text="YOUR SPEAKING ANSWER",
            bg=c["panel"], fg=c["muted"],
            font=("Segoe UI", 9, "bold")
        ).pack(anchor="w", padx=20, pady=(17, 5))
        self.speaking_text = tk.Text(
            body, height=8, wrap="word",
            bg=c["input"], fg=c["text"], insertbackground=c["text"],
            relief="flat", bd=0, padx=14, pady=12,
            font=("Segoe UI", 11)
        )
        self.speaking_text.pack(fill="both", expand=True, padx=20)

        row = tk.Frame(body, bg=c["panel"])
        row.pack(fill="x", padx=20, pady=15)
        self.timer_label = tk.Label(
            row, text="01:00", bg=c["panel"], fg=c["gold"],
            font=("Segoe UI", 15, "bold")
        )
        self.timer_label.pack(side="left")
        self.big_button(row, "START 60s", self.start_timer, c["accent"])
        self.big_button(row, "CHECK ANSWER", self.check_speaking, c["green"])
        self.new_topic()
    def new_topic(self):
        category = self.topic_category.get()
        topic = random.choice(TOPICS[category])
        self.topic_label.config(text=topic)
        self.speaking_text.delete("1.0", "end")
        self.timer_label.config(text="01:00")
        self.status_var.set(f"SPEAKING • {category}")
    def start_timer(self):
        self.remaining = 60
        self.tick_timer()
    def tick_timer(self):
        if self.remaining < 0:
            return
        self.timer_label.config(text=f"00:{self.remaining:02d}")
        self.remaining -= 1
        self.timer_job = self.root.after(1000, self.tick_timer)
    def check_speaking(self):
        text = self.speaking_text.get("1.0", "end").strip()
        c = self.themes[self.theme_name]
        if len(text.split()) < 8:
            messagebox.showinfo(
                "Keep going",
                "Try to speak or write at least 8 words. The goal is to express a complete idea."
            )
            return
        self.stats["xp"] += 20
        self.stats["sessions"] += 1
        self.stats["streak"] += 1
        self.stats["best_streak"] = max(self.stats["best_streak"], self.stats["streak"])
        self.save()
        self.refresh_header()
        self.status_var.set("SPEAKING PRACTICE COMPLETE • +20 XP")
        messagebox.showinfo(
            "Good work",
            "Your practice is recorded. Now say the same answer aloud once more without reading it."
        )
    def show_vocabulary(self):
        self.clear()
        c = self.themes[self.theme_name]
        self.title("Vocabulary Lab", "Your personal word bank — add as many words as you want.")
        form = self.card()
        form.pack(fill="x", pady=(0, 10))
        vars_ = [tk.StringVar() for _ in range(3)]
        self.word_vars = vars_
        for i, label in enumerate(("ENGLISH", "PERSIAN MEANING", "EXAMPLE SENTENCE")):
            tk.Label(form, text=label, bg=c["panel"], fg=c["muted"],
                     font=("Segoe UI", 8, "bold")).grid(row=0, column=i, sticky="w", padx=10, pady=(12, 5))
            tk.Entry(
                form, textvariable=vars_[i], width=27,
                bg=c["input"], fg=c["text"], insertbackground=c["text"],
                relief="flat", font=("Segoe UI", 10)
            ).grid(row=1, column=i, padx=10, pady=(0, 12), ipady=8)
        tk.Button(
            form, text="ADD", command=self.add_word,
            bg=c["panel2"], fg=c["accent"], activebackground=c["hover"],
            relief="flat", bd=0, padx=20, pady=9,
            font=("Segoe UI", 9, "bold"), cursor="hand2"
        ).grid(row=1, column=3, padx=8)
        search = tk.Frame(self.content, bg=c["bg"])
        search.pack(fill="x", pady=(0, 10))
        tk.Label(search, text="SEARCH", bg=c["bg"], fg=c["muted"],
                 font=("Segoe UI", 8, "bold")).pack(side="left", padx=(0, 8))
        tk.Entry(
            search, textvariable=self.search_var,
            bg=c["input"], fg=c["text"], insertbackground=c["text"],
            relief="flat", font=("Segoe UI", 10), width=45
        ).pack(side="left", ipady=8)
        table_card = self.card()
        table_card.pack(fill="both", expand=True)
        style = ttk.Style()
        try:
            style.theme_use("clam")
            style.configure(
                "Treeview",
                background=c["panel"], fieldbackground=c["panel"],
                foreground=c["text"], rowheight=31,
                borderwidth=0, font=("Segoe UI", 9)
            )
            style.configure(
                "Treeview.Heading",
                background=c["panel2"], foreground=c["text"],
                font=("Segoe UI", 9, "bold")
            )
        except tk.TclError:
            pass
        self.tree = ttk.Treeview(
            table_card, columns=("English", "Meaning", "Example", "Mastery"),
            show="headings"
        )
        widths = (180, 260, 520, 90)
        for col, width in zip(("English", "Meaning", "Example", "Mastery"), widths):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=width, anchor="w")
        self.tree.pack(side="left", fill="both", expand=True, padx=10, pady=10)
        scroll = ttk.Scrollbar(table_card, orient="vertical", command=self.tree.yview)
        scroll.pack(side="right", fill="y", pady=10)
        self.tree.configure(yscrollcommand=scroll.set)
        self.filter_words()
    def filter_words(self):
        if not hasattr(self, "tree"):
            return
        query = self.search_var.get().strip().lower()
        for item in self.tree.get_children():
            self.tree.delete(item)
        for w in self.words:
            blob = f"{w['en']} {w['fa']} {w['example']}".lower()
            if not query or query in blob:
                self.tree.insert("", "end", values=(
                    w["en"], w["fa"], w["example"], f"{w.get('mastery', 0)}%"
                ))
    def add_word(self):
        c = self.themes[self.theme_name]
        en, fa, ex = [v.get().strip() for v in self.word_vars]
        if not en or not fa:
            messagebox.showwarning("Vocabulary", "English word and meaning are required.")
            return
        if any(w["en"].lower() == en.lower() for w in self.words):
            messagebox.showwarning("Vocabulary", "This word already exists.")
            return
        self.words.append({
            "en": en, "fa": fa,
            "example": ex or f"I am learning the word '{en}'.",
            "mastery": 0
        })
        self.save()
        for v in self.word_vars:
            v.set("")
        self.filter_words()
        self.status_var.set(f"ADDED • {en}")
    def show_phrases(self):
        self.clear()
        c = self.themes[self.theme_name]
        self.title("Conversation Phrases", "Natural chunks you can reuse immediately in real conversations.")

        card = self.card()
        card.pack(fill="both", expand=True)
        self.phrase_index = random.randrange(len(self.data["phrases"]))
        self.phrase_card = tk.Label(
            card, text="", bg=c["panel"], fg=c["text"],
            font=("Segoe UI", 28, "bold"), wraplength=780
        )
        self.phrase_card.pack(pady=(60, 12))
        self.phrase_fa = tk.Label(
            card, text="", bg=c["panel"], fg=c["gold"],
            font=("Segoe UI", 17, "bold")
        )
        self.phrase_fa.pack(pady=7)
        self.phrase_ex = tk.Label(
            card, text="", bg=c["panel"], fg=c["muted"],
            font=("Segoe UI", 11), wraplength=780
        )
        self.phrase_ex.pack(pady=10)
        self.big_button(card, "NEXT PHRASE", self.next_phrase, c["accent"])
        self.next_phrase()
    def next_phrase(self):
        p = self.data["phrases"][self.phrase_index]
        self.phrase_card.config(text=p["en"])
        self.phrase_fa.config(text=p["fa"])
        self.phrase_ex.config(text=f"“{p['example']}”")
        self.phrase_index = random.randrangelen(self.data["phrases"])
    def show_grammar(self):
        self.clear()
        c = self.themes[self.theme_name]
        self.title("Grammar Guide", "A compact reference for the structures you need to speak accurately.")
        outer = self.card()
        outer.pack(fill="both", expand=True)
        canvas = tk.Canvas(outer, bg=c["panel"], highlightthickness=0)
        scroll = ttk.Scrollbar(outer, orient="vertical", command=canvas.yview)
        inner = tk.Frame(canvas, bg=c["panel"])
        inner.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=inner, anchor="nw", width=850)
        canvas.configure(yscrollcommand=scroll.set)
        canvas.pack(side="left", fill="both", expand=True, padx=8, pady=8)
        scroll.pack(side="right", fill="y", pady=8)

        for i, (name, use, example) in enumerate(GRAMMAR, 1):
            row = tk.Frame(inner, bg=c["panel2"] if i % 2 == 0 else c["panel"])
            row.pack(fill="x", padx=10, pady=2)
            tk.Label(row, text=f"{i:02d}", width=4, bg=row["bg"], fg=c["accent"],
                     font=("Segoe UI", 9, "bold")).pack(side="left", padx=8, pady=12)
            box = tk.Frame(row, bg=row["bg"])
            box.pack(side="left", fill="x", expand=True, pady=10)
            tk.Label(box, text=name, bg=row["bg"], fg=c["text"],
                     font=("Segoe UI", 11, "bold")).pack(anchor="w")
            tk.Label(box, text=use, bg=row["bg"], fg=c["muted"],
                     font=("Segoe UI", 9)).pack(anchor="w", pady=2)
            tk.Label(box, text=example, bg=row["bg"], fg=c["gold"],
                     font=("Segoe UI", 9, "italic")).pack(anchor="w")
    def show_progress(self):
        self.clear()
        c = self.themes[self.theme_name]
        self.title("Progress Center", "Track your consistency and see where your training stands.")
        stats = self.card()
        stats.pack(fill="x")
        entries = [
            ("Questions answered", self.stats["answered"]),
            ("Correct answers", self.stats["correct"]),
            ("Accuracy", self.accuracy()),
            ("Current streak", self.stats["streak"]),
            ("Best streak", self.stats["best_streak"]),
            ("Learning sessions", self.stats["sessions"]),
            ("Vocabulary size", len(self.words)),
            ("Total XP", self.stats["xp"]),
        ]
        for i, (name, value) in enumerate(entries):
            col = i % 2
            row = i // 2
            stats.columnconfigure(col, weight=1)
            box = tk.Frame(stats, bg=c["panel2"])
            box.grid(row=row, column=col, sticky="ew", padx=8, pady=5)
            tk.Label(box, text=name.upper(), bg=c["panel2"], fg=c["muted"],
                     font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=15, pady=(9, 1))
            tk.Label(box, text=str(value), bg=c["panel2"], fg=c["text"],
                     font=("Segoe UI", 16, "bold")).pack(anchor="w", padx=15, pady=(0, 9))
        mastery = self.card()
        mastery.pack(fill="both", expand=True, pady=14)
        tk.Label(mastery, text="VOCABULARY MASTERY", bg=c["panel"], fg=c["text"],
                 font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=20, pady=(18, 8))
        avg = (
            sum(w.get("mastery", 0) for w in self.words) / len(self.words)
            if self.words else 0
        )
        tk.Label(
            mastery, text=f"{avg:.0f}% average mastery",
            bg=c["panel"], fg=c["accent"],
            font=("Segoe UI", 22, "bold")
        ).pack(anchor="w", padx=20)
        bar_bg = tk.Frame(mastery, bg=c["line"], height=18)
        bar_bg.pack(fill="x", padx=20, pady=15)
        fill = tk.Frame(bar_bg, bg=c["green"], height=18)
        fill.place(relwidth=min(1, avg / 100), relheight=1)
        tk.Label(
            mastery,
            text="Keep practicing words with low mastery. Recognition is only the first step; fluent production is the goal.",
            bg=c["panel"], fg=c["muted"], wraplength=800,
            font=("Segoe UI", 10)
        ).pack(anchor="w", padx=20, pady=4)
    def close(self):
        self.save()
        self.root.destroy()
if __name__ == "__main__":
    root = tk.Tk()
    app = LinguaLabUltimate(root)
    root.mainloop()
