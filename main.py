"""
УМНЫЕ ИГРЫ ДЛЯ МАЛЫШЕЙ / هوښيارې لوبې د ماشومانو لپاره
Android-приложение (Kivy). Русский и пушту.
"""
import os
import random

from kivy.app import App
from kivy.clock import Clock
from kivy.core.text import LabelBase
from kivy.metrics import sp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.utils import platform

try:
    import arabic_reshaper
    from bidi.algorithm import get_display
except ImportError:  # без этих пакетов пушту отображается некорректно
    arabic_reshaper = None

# Шрифт с арабской вязью (NotoNaskhArabic-Regular.ttf) кладётся рядом с main.py
HERE = os.path.dirname(os.path.abspath(__file__))
ARABIC_FONT = os.path.join(HERE, "NotoNaskhArabic-Regular.ttf")
if os.path.exists(ARABIC_FONT):
    LabelBase.register(name="Arabic", fn_regular=ARABIC_FONT)
    ARABIC_FONT_NAME = "Arabic"
else:
    ARABIC_FONT_NAME = "Roboto"

state = {"lang": "ru", "stars": 0, "mem": None}

COLORS = {
    "red": (1, 0.25, 0.25, 1), "green": (0.2, 0.8, 0.2, 1),
    "blue": (0.25, 0.5, 1, 1), "yellow": (1, 0.85, 0.1, 1),
    "purple": (0.6, 0.3, 0.9, 1), "orange": (1, 0.55, 0.1, 1),
}

TEXT = {
    "ru": {
        "title": "УМНЫЕ ИГРЫ", "choose_game": "Выбери игру",
        "stars": "Звёздочки", "back": "В меню", "exit": "Выход",
        "praise": ["Молодец!", "Отлично!", "Ты супер!", "Браво!", "Умница!"],
        "wrong": "Почти! Правильно: {}",
        "count": "Считаем", "count_q": "Сколько предметов?",
        "colors": "Цвета", "colors_q": "Какого цвета квадратик?",
        "odd": "Что лишнее?", "odd_q": "Какой предмет лишний?",
        "memory": "Найди пару", "memory_q": "Открой две одинаковые карточки",
        "memory_done": "Ты нашёл все пары!",
        "seq": "Что дальше?", "seq_q": "Продолжи ряд чисел",
        "colors_names": {"red": "красный", "green": "зелёный",
                         "blue": "синий", "yellow": "жёлтый",
                         "purple": "фиолетовый", "orange": "оранжевый"},
        "items": {"dog": "собака", "cat": "кошка", "frog": "лягушка",
                  "rabbit": "заяц", "monkey": "обезьянка",
                  "apple": "яблоко", "banana": "банан", "grape": "виноград",
                  "strawberry": "клубника", "car": "машина",
                  "bus": "автобус", "bicycle": "велосипед",
                  "plane": "самолёт"},
    },
    "ps": {
        "title": "هوښيارې لوبې", "choose_game": "یوه لوبه وټاکه",
        "stars": "ستوري", "back": "مېنو", "exit": "وتل",
        "praise": ["ښه کار!", "ډېر ښه!", "ته ستوری یې!", "آفرین!", "ته هوښیاره یې!"],
        "wrong": "نږدې! سم ځواب: {}",
        "count": "شمېرل", "count_q": "څو توکي دي؟",
        "colors": "رنګونه", "colors_q": "دا مربع د کوم رنګ ده؟",
        "odd": "کوم توپیر لري؟", "odd_q": "کوم توکی توپیر لري؟",
        "memory": "جوړه ومومه", "memory_q": "دوه ورته کارتونه خلاص کړه",
        "memory_done": "ته ټولې جوړې وموندې!",
        "seq": "بل څه دی؟", "seq_q": "د شمېرو لړۍ بشپړه کړه",
        "colors_names": {"red": "سور", "green": "شنه", "blue": "نیلی",
                         "yellow": "ژېړ", "purple": "ارغواني",
                         "orange": "نارنجي"},
        "items": {"dog": "سپی", "cat": "پیشو", "frog": "څرګند",
                  "rabbit": "خرگوش", "monkey": "بندر",
                  "apple": "مڼه", "banana": "کېله", "grape": "انګور",
                  "strawberry": "ستابري", "car": "موټر",
                  "bus": "بس", "bicycle": "سایکل", "plane": "الوتکه"},
    },
}

# Группы для «Что лишнее?»: ключ группы -> список ключей предметов
GROUPS = {
    "animals": ["dog", "cat", "frog", "rabbit", "monkey"],
    "fruits": ["apple", "banana", "grape", "strawberry"],
    "transport": ["car", "bus", "bicycle", "plane"],
}
MEMORY_SYMBOLS = ["●", "★", "♥"]


def t(key):
    return TEXT[state["lang"]][key]


def shape(text):
    """Пушту пишется справа налево и с соединением букв.
    На Android текстовый движок Kivy не умеет это делать, поэтому готовим текст сами.
    На компьютере движок Pango уже умеет, там текст не меняем."""
    if platform != "android":
        return text
    has_arabic = any("\u0600" <= ch <= "\u06FF" for ch in text)
    if has_arabic and arabic_reshaper:
        return get_display(arabic_reshaper.reshape(text))
    return text


def font():
    return ARABIC_FONT_NAME if state["lang"] == "ps" else "Roboto"


# ---------------------------------------------------------------------------
# Генераторы вопросов: возвращают (вопрос, визуал, варианты, индекс верного, верный текст, цвет визуала)
# ---------------------------------------------------------------------------
def make_count():
    n = random.randint(1, 5)
    wrong = set()
    while len(wrong) < 2:
        x = random.randint(1, 6)
        if x != n:
            wrong.add(x)
    choices = [str(n)] + [str(x) for x in wrong]
    random.shuffle(choices)
    return (t("count_q"), "  ".join(["●"] * n), choices,
            choices.index(str(n)), str(n), None)


def make_colors():
    key = random.choice(list(COLORS.keys()))
    names = TEXT[state["lang"]]["colors_names"]
    others = [names[k] for k in COLORS if k != key]
    choices = [names[key]] + random.sample(others, 2)
    random.shuffle(choices)
    return (t("colors_q"), "■ ■ ■", choices,
            choices.index(names[key]), names[key], COLORS[key])


def make_odd():
    odd_group, common_group = random.sample(list(GROUPS.keys()), 2)
    common = random.sample(GROUPS[common_group], 3)
    odd = random.choice(GROUPS[odd_group])
    items = common + [odd]
    random.shuffle(items)
    names = TEXT[state["lang"]]["items"]
    choices = [names[k] for k in items]
    return (t("odd_q"), "", choices, items.index(odd), names[odd], None)


def make_seq():
    start = random.randint(1, 6)
    step = random.randint(1, 3)
    seq = [start + step * i for i in range(4)]
    answer = start + step * 4
    wrong = set()
    while len(wrong) < 2:
        x = answer + random.choice([-2, -1, 1, 2, 3])
        if x > 0 and x != answer:
            wrong.add(x)
    choices = [str(answer)] + [str(x) for x in wrong]
    random.shuffle(choices)
    visual = ",  ".join(str(x) for x in seq) + ",  ?"
    return (t("seq_q"), visual, choices,
            choices.index(str(answer)), str(answer), None)


GAMES = [("count", make_count), ("colors", make_colors),
         ("odd", make_odd), ("seq", make_seq), ("memory", None)]


# ---------------------------------------------------------------------------
# Интерфейс
# ---------------------------------------------------------------------------
class KidsGameApp(App):
    def build(self):
        self.box = BoxLayout(orientation="vertical", padding=20, spacing=15)
        self.show_language()
        return self.box

    # --- helpers ---
    def screen(self, widgets):
        self.box.clear_widgets()
        for w in widgets:
            self.box.add_widget(w)

    def label(self, text, size=26, height=None):
        lbl = Label(text=shape(text), font_size=sp(size), font_name=font(),
                    halign="center", valign="middle")
        lbl.bind(width=lambda inst, w: setattr(inst, "text_size", (w, None)))
        if height:
            lbl.size_hint_y = None
            lbl.height = height
        return lbl

    def button(self, text, callback, size=22):
        btn = Button(text=shape(text), font_size=sp(size), font_name=font(),
                     size_hint_y=None, height=sp(70))
        btn.bind(on_release=lambda *_: callback())
        return btn

    def stars_label(self):
        return self.label(f"{t('stars')}: {state['stars']}", 18, sp(30))

    # --- screens ---
    def show_language(self):
        self.screen([
            self.label("Выбери язык  /  ژبه وټاکه", 26),
            self.button("Русский", lambda: self.set_lang("ru")),
            self.button("پښتو", lambda: self.set_lang("ps")),
        ])

    def set_lang(self, lang):
        state["lang"] = lang
        self.show_menu()

    def show_menu(self):
        widgets = [self.label(t("title"), 30, sp(60)),
                   self.label(t("choose_game"), 20, sp(40)),
                   self.stars_label()]
        for key, _ in GAMES:
            widgets.append(self.button(t(key),
                                       lambda k=key: self.start_game(k)))
        widgets.append(self.button(t("exit"), lambda: App.get_running_app().stop()))
        self.screen(widgets)

    def start_game(self, key):
        state["game"] = key
        if key == "memory":
            self.start_memory()
        else:
            self.next_question()

    def next_question(self):
        make = dict(GAMES)[state["game"]]
        prompt, visual, choices, correct_idx, correct_text, vcolor = make()
        vis = self.label(visual or " ", 40, sp(90))
        if vcolor:
            vis.color = vcolor
        widgets = [self.label(t(state["game"]), 22, sp(40)),
                   self.stars_label(),
                   self.label(prompt, 22, sp(60)),
                   vis]
        for i, choice in enumerate(choices):
            widgets.append(self.button(
                choice,
                lambda i=i: self.answer(i, correct_idx, correct_text)))
        widgets.append(self.button(t("back"), self.show_menu))
        self.screen(widgets)

    def answer(self, index, correct_idx, correct_text):
        if index == correct_idx:
            state["stars"] += 1
            msg = random.choice(t("praise"))
        else:
            msg = t("wrong").format(correct_text)
        self.screen([self.label(msg, 32, sp(120)), self.stars_label()])
        Clock.schedule_once(lambda dt: self.next_question(), 1.6)

    # --- memory game ---
    def start_memory(self):
        cards = MEMORY_SYMBOLS[:] * 2
        random.shuffle(cards)
        state["mem"] = {"cards": cards, "open": [], "matched": set()}
        self.draw_memory()

    def draw_memory(self):
        m = state["mem"]
        grid = GridLayout(cols=3, spacing=10, size_hint_y=1)
        for i, sym in enumerate(m["cards"]):
            shown = i in m["matched"] or i in m["open"]
            btn = Button(text=sym if shown else str(i + 1),
                         font_size=sp(40))
            btn.bind(on_release=lambda *_, idx=i: self.flip(idx))
            grid.add_widget(btn)
        self.screen([self.label(t("memory"), 22, sp(40)),
                     self.stars_label(),
                     self.label(t("memory_q"), 18, sp(50)),
                     grid,
                     self.button(t("back"), self.show_menu)])

    def flip(self, idx):
        m = state["mem"]
        if idx in m["matched"] or idx in m["open"] or len(m["open"]) == 2:
            return
        m["open"].append(idx)
        self.draw_memory()
        if len(m["open"]) == 2:
            a, b = m["open"]
            if m["cards"][a] == m["cards"][b]:
                m["matched"] |= {a, b}
                m["open"] = []
                state["stars"] += 1
                if len(m["matched"]) == len(m["cards"]):
                    state["stars"] += 2
                    self.screen([self.label(t("memory_done"), 30, sp(120)),
                                 self.stars_label()])
                    Clock.schedule_once(lambda dt: self.show_menu(), 2)
                else:
                    self.draw_memory()
            else:
                Clock.schedule_once(lambda dt: self.close_open(), 1.0)

    def close_open(self):
        state["mem"]["open"] = []
        self.draw_memory()


if __name__ == "__main__":
    KidsGameApp().run()
