#!/usr/bin/env python3
"""
BOMB DEFUSAL - a ticking-clock puzzle game for your terminal.

Every level is a new bomb with several modules (puzzles) on it. Solve them all
before the timer hits zero. Wrong answers cost you a strike AND 5 seconds.
Three strikes and it blows up.

Run:      python3 defuse.py
Windows:  pip install windows-curses   (then run the same command)
"""
import curses
import json
import os
import random
import time

SAVE = os.path.join(os.path.expanduser("~"), ".bomb_defusal_highscore.json")
PENALTY = 5          # seconds lost per wrong answer
MAX_STRIKES = 3

WIRE_COLORS = {"RED": 3, "BLUE": 5, "YELLOW": 2, "GREEN": 1, "WHITE": 6}
BOMB_WORDS = ["fuse", "timer", "wire", "defuse", "circuit", "trigger", "payload",
              "battery", "capacitor", "detonator", "sensor", "relay", "switch"]

# name, flavour, modules, seconds, kinds, rearm_events, Yup!
ALL = ["wires", "math", "sequence", "binary", "memory", "scramble"]
LEVELS = [
    ("TRAINING BOMB", "Relax. This one is basically a toy.",      2, 60, ["wires", "math"], False),
    ("PARKING GARAGE", "Someone left a package. Of course.",      3, 75, ["wires", "math", "sequence"], False),
    ("BANK VAULT", "Robbers had a hobby: electronics.",           3, 60, ["wires", "math", "sequence", "binary"], False),
    ("SUBWAY STATION", "Rush hour. Rushing is your problem now.", 4, 80, ["wires", "math", "sequence", "binary", "memory"], True),
    ("EMBASSY", "Diplomatic immunity does not cover bombs.",      4, 65, ALL, True),
    ("STADIUM", "Eighty thousand fans. No pressure.",             5, 85, ALL, True),
    ("NUCLEAR PLANT", "This is the one. Do not blink.",           5, 65, ALL, True),
]


def level_cfg(i):
    if i < len(LEVELS):
        return LEVELS[i]
    n = i - len(LEVELS) + 1
    return (f"DOOMSDAY {n}", "There is no safe bomb anymore.", 5, max(40, 65 - 4 * n), ALL, True)


# ---------------------------------------------------------------- modules
class Module:
    def __init__(self, kind, now, level):
        self.kind, self.born, self.level = kind, now, level
        self.armed = True
        self.hide_after = None
        self.wires = []
        getattr(self, "_make_" + kind)()

    def _make_wires(self):
        self.label = "WIRES"
        while True:
            ws = [random.choice(list(WIRE_COLORS)) for _ in range(5)]
            rule = random.choice(["dup", "last", "after"])
            if rule == "dup":
                idx = next((i for i, c in enumerate(ws) if ws.count(c) > 1), None)
                if idx is None:
                    continue
                hint = "Cut the FIRST wire whose color appears more than once"
                ans = idx + 1
            elif rule == "last":
                c = random.choice(ws)
                ans = max(i for i, x in enumerate(ws) if x == c) + 1
                hint = f"Cut the LAST {c} wire"
            else:
                c = random.choice(ws[:-1])
                ans = ws.index(c) + 2
                hint = f"Cut the wire right AFTER the first {c} wire"
            break
        self.wires, self.hint, self.answer = ws, hint + "  (type its number)", str(ans)

    def _make_math(self):
        self.label = "MATH"
        a, b, c = random.randint(3, 15), random.randint(2, 12), random.randint(2, 20)
        expr = random.choice([f"{a} + {b}", f"{a + b} - {b}", f"{a} * {b}"])
        if self.level >= 3 and random.random() < 0.5:
            expr += f" + {c}"
        self.text, self.hint = expr + " = ?", "Type the result"
        self.answer = str(eval(expr))

    def _make_sequence(self):
        self.label = "SEQUENCE"
        k = random.choice(["arith", "geo", "squares", "alt"])
        if k == "arith":
            s, d = random.randint(1, 20), random.randint(2, 9)
            seq = [s + d * i for i in range(5)]
        elif k == "geo":
            s, r = random.randint(1, 4), random.choice([2, 3])
            seq = [s * r ** i for i in range(5)]
        elif k == "squares":
            n = random.randint(1, 6)
            seq = [(n + i) ** 2 for i in range(5)]
        else:  # alternating steps: +a, +b, +a, +b, then +a
            s, a, b = random.randint(1, 10), random.randint(1, 4), random.randint(5, 9)
            seq = [s]
            for i in range(5):
                seq.append(seq[-1] + (a if i % 2 == 0 else b))
        # show every term except the last; the last one is the answer
        self.answer = str(seq[-1])
        self.text = "  ".join(map(str, seq[:-1])) + "  ?"
        self.hint = "Type the next number"

    def _make_binary(self):
        self.label = "BINARY"
        n = random.randint(5, min(63, 15 + self.level * 6))
        if random.random() < 0.5:
            self.text, self.answer = f"{bin(n)[2:]} (binary) = ? (decimal)", str(n)
            self.hint = "Convert to decimal"
        else:
            self.text, self.answer = f"{n} (decimal) = ? (binary)", bin(n)[2:]
            self.hint = "Convert to binary (only 1s and 0s)"

    def _make_memory(self):
        self.label = "MEMORY"
        size = min(6, 4 + self.level // 3)
        self.answer = "".join(random.choice("0123456789") for _ in range(size))
        self.hide_after = self.born + 3.0
        self.hint = "Memorize the code. It hides in 3 seconds!"

    def _make_scramble(self):
        self.label = "UNSCRAMBLE"
        w = random.choice(BOMB_WORDS)
        letters = list(w)
        for _ in range(20):
            random.shuffle(letters)
            if "".join(letters) != w:
                break
        self.text, self.answer, self.hint = "".join(letters).upper(), w, "Type the real word"

    def segments(self, now):
        """The puzzle line as a list of (text, color_pair)."""
        if self.kind == "wires":
            segs = []
            for i, c in enumerate(self.wires, 1):
                segs.append((f"{i}:", 0))
                segs.append((c, WIRE_COLORS[c]))
                segs.append(("  ", 0))
            return segs
        if self.kind == "memory":
            if now < self.hide_after:
                return [("CODE  " + self.answer, 4)]
            return [("CODE  " + "*" * len(self.answer), 3)]
        return [(self.text, 4)]


# ---------------------------------------------------------------- big digits
DIGITS = {
    "0": (" _ ", "| |", "|_|"), "1": ("   ", "  |", "  |"),
    "2": (" _ ", " _|", "|_ "), "3": (" _ ", " _|", " _|"),
    "4": ("   ", "|_|", "  |"), "5": (" _ ", "|_ ", " _|"),
    "6": (" _ ", "|_ ", "|_|"), "7": (" _ ", "  |", "  |"),
    "8": (" _ ", "|_|", "|_|"), "9": (" _ ", "|_|", " _|"),
    ":": ("   ", " . ", " . "), ".": ("   ", "   ", " . "),
}


def big(text):
    return [" ".join(DIGITS[c][r] for c in text) for r in range(3)]


# ---------------------------------------------------------------- game
class Game:
    def __init__(self, s):
        self.s = s
        self.score = 0
        self.best = self.load_best()
        self.h, self.w = s.getmaxyx()

    def load_best(self):
        try:
            with open(SAVE) as f:
                return json.load(f).get("best", 0)
        except Exception:
            return 0

    def save_best(self):
        if self.score > self.best:
            self.best = self.score
            try:
                with open(SAVE, "w") as f:
                    json.dump({"best": self.best}, f)
            except Exception:
                pass

    def put(self, y, x, text, attr=0):
        try:
            if 0 <= y < self.h and x < self.w:
                self.s.addstr(y, max(0, x), text[: max(0, self.w - x - 1)], attr)
        except curses.error:
            pass

    def center(self, y, text, attr=0):
        self.put(y, max(0, (self.w - len(text)) // 2), text, attr)

    def screen(self, lines):
        self.s.erase()
        self.h, self.w = self.s.getmaxyx()
        top = max(1, (self.h - len(lines)) // 2)
        for i, (txt, attr) in enumerate(lines):
            self.center(top + i, txt, attr)
        self.s.refresh()
        self.s.nodelay(False)
        self.s.getch()
        self.s.nodelay(True)
        curses.flushinp()

    def explode(self):
        self.h, self.w = self.s.getmaxyx()
        cy, cx = self.h // 2, self.w // 2
        for frame in range(1, 16):
            r = frame * 1.8
            for y in range(self.h - 1):
                for x in range(self.w - 1):
                    dx, dy = (x - cx) / 2.0, y - cy
                    if dx * dx + dy * dy < r * r:
                        ch = random.choice("*#@%&+x.")
                        col = curses.color_pair(random.choice([2, 3, 3]))
                        try:
                            self.s.addch(y, x, ch, col | curses.A_BOLD)
                        except curses.error:
                            pass
            self.s.refresh()
            time.sleep(0.07)
        curses.flash()

    # -------------------------------------------------- one bomb
    def run_level(self, idx):
        name, _, n_mods, seconds, kinds, rearm = level_cfg(idx)
        G, Y, R, C = (curses.color_pair(i) for i in (1, 2, 3, 4))
        start = time.time()
        deadline = start + seconds
        mods = []
        for i in range(n_mods):
            kind = kinds[i] if i < len(kinds) and i < 2 else random.choice(kinds)
            mods.append(Module(kind, start, idx + 1))
        strikes, buf = 0, ""
        msg, msg_col, msg_until = "", 0, 0
        last_sec = int(seconds)
        next_rearm = start + random.uniform(12, 20)

        while True:
            now = time.time()
            remaining = deadline - now
            self.h, self.w = self.s.getmaxyx()

            # ---- input
            while True:
                ch = self.s.getch()
                if ch == -1:
                    break
                if ch in (10, 13, curses.KEY_ENTER):
                    text, buf = buf.strip().lower(), ""
                    if not text:
                        continue
                    parts = text.split(None, 1)
                    target, ans = None, text
                    if len(parts) == 2 and parts[0].isdigit() and 1 <= int(parts[0]) <= n_mods:
                        target, ans = int(parts[0]) - 1, parts[1].strip()
                    good = None
                    if target is not None:
                        m = mods[target]
                        if not m.armed:
                            msg, msg_col, msg_until = f"Module {target + 1} is already defused", Y, now + 1.5
                            continue
                        good = m if m.answer == ans else None
                    else:
                        good = next((m for m in mods if m.armed and m.answer == ans), None)
                    if good:
                        good.armed = False
                        msg, msg_col, msg_until = f"CLICK! Module {mods.index(good) + 1} defused", G, now + 1.5
                    else:
                        strikes += 1
                        deadline -= PENALTY
                        msg, msg_col, msg_until = f"STRIKE {strikes}!  -{PENALTY} seconds", R, now + 1.8
                        curses.beep()
                elif ch in (8, 127, curses.KEY_BACKSPACE):
                    buf = buf[:-1]
                elif 32 <= ch < 127 and len(buf) < 30:
                    buf += chr(ch)

            remaining = deadline - time.time()

            # ---- sabotage: a defused module re-arms with a new puzzle
            if rearm and now >= next_rearm:
                done = [i for i, m in enumerate(mods) if not m.armed]
                if done and any(m.armed for m in mods):
                    i = random.choice(done)
                    mods[i] = Module(random.choice(kinds), now, idx + 1)
                    msg, msg_col, msg_until = f"SABOTAGE! Module {i + 1} re-armed!", R, now + 2.5
                    curses.beep()
                next_rearm = now + random.uniform(12, 20)

            # ---- end conditions
            if strikes >= MAX_STRIKES:
                return "boom", "Three strikes. The bomb lost patience.", 0, strikes
            if remaining <= 0:
                return "boom", "The timer hit zero.", 0, strikes
            if not any(m.armed for m in mods):
                return "clear", "", remaining, strikes

            sec = int(remaining)
            if remaining < 10 and sec != last_sec:
                curses.beep()
            last_sec = sec

            # ---- draw
            self.s.erase()
            flash = remaining < 10 and int(remaining * 2) % 2 == 0
            self.put(0, 0, f" BOMB DEFUSAL :: LVL {idx + 1} {name} ".ljust(self.w - 1),
                     curses.A_REVERSE | (R if flash else C))
            mm, ss = int(remaining // 60), int(remaining % 60)
            tenth = int((remaining * 10) % 10)
            tcol = G if remaining > 30 else (Y if remaining > 10 else R)
            for r, row in enumerate(big(f"{mm:02d}:{ss:02d}.{tenth}")):
                self.put(2 + r, 2, row, tcol | curses.A_BOLD | (curses.A_REVERSE if flash else 0))
            sx = 34
            self.put(2, sx, f"SCORE    {self.score}")
            marks = "".join("[X]" if i < strikes else "[ ]" for i in range(MAX_STRIKES))
            self.put(3, sx, "STRIKES  " + marks, R if strikes else 0)
            self.put(4, sx, f"MODULES  {sum(not m.armed for m in mods)}/{n_mods} defused")

            y = 6
            for i, m in enumerate(mods, 1):
                if m.armed:
                    self.put(y, 0, f"[{i}] {m.label:<11}ARMED", Y | curses.A_BOLD)
                    x = 4
                    for txt, col in m.segments(now):
                        attr = curses.color_pair(col) if col else 0
                        self.put(y + 1, x, txt, attr | curses.A_BOLD)
                        x += len(txt)
                    hint = m.hint if not (m.kind == "memory" and now >= m.hide_after) \
                        else "Type the code you memorized"
                    self.put(y + 2, 4, hint, curses.A_DIM)
                else:
                    self.put(y, 0, f"[{i}] {m.label:<11}DEFUSED", G | curses.A_BOLD)
                y += 3

            if time.time() < msg_until:
                self.put(self.h - 3, 0, msg, msg_col | curses.A_BOLD)
            self.put(self.h - 2, 0, "> " + buf)
            self.s.move(self.h - 2, min(self.w - 2, 2 + len(buf)))
            self.s.refresh()
            time.sleep(0.03)

    # -------------------------------------------------- whole run
    def play(self):
        self.score = 0
        idx = 0
        while True:
            name, flavour, n_mods, seconds, *_ = level_cfg(idx)
            self.screen([
                (f"BOMB #{idx + 1}", curses.color_pair(4) | curses.A_BOLD),
                (name, curses.color_pair(3) | curses.A_BOLD), ("", 0),
                (flavour, 0), ("", 0),
                (f"{n_mods} modules   {seconds} seconds   3 strikes", curses.color_pair(2)), ("", 0),
                ("Format:  <module number> <answer>     e.g.  2 13", 0),
                ("Or just type the answer if you are sure which one it is.", 0), ("", 0),
                ("Press any key to START THE CLOCK", curses.A_BOLD),
            ])
            result, why, remaining, strikes = self.run_level(idx)
            if result == "boom":
                self.explode()
                self.save_best()
                self.screen([
                    ("*** B O O M ***", curses.color_pair(3) | curses.A_BOLD), ("", 0),
                    (why, 0), ("", 0),
                    (f"You made it to bomb #{idx + 1}", 0),
                    (f"Score {self.score}    Best {self.best}", 0), ("", 0),
                    ("Press any key...", 0),
                ])
                return
            _, _, n_mods, *_ = level_cfg(idx)
            gained = n_mods * 100 + int(remaining) * 10 + (500 if strikes == 0 else 0)
            self.score += gained
            self.save_best()
            perfect = "  PERFECT RUN! +500" if strikes == 0 else ""
            self.screen([
                ("BOMB DEFUSED", curses.color_pair(1) | curses.A_BOLD), ("", 0),
                (f"{remaining:0.1f} seconds to spare   strikes: {strikes}", 0),
                (f"+{gained} points{perfect}", curses.color_pair(2)),
                (f"Total {self.score}", 0), ("", 0),
                ("Press any key for the next bomb...", 0),
            ])
            idx += 1


def main(stdscr):
    curses.curs_set(1)
    stdscr.nodelay(True)
    stdscr.keypad(True)
    curses.start_color()
    for i, c in enumerate((curses.COLOR_GREEN, curses.COLOR_YELLOW, curses.COLOR_RED,
                           curses.COLOR_CYAN, curses.COLOR_BLUE, curses.COLOR_WHITE), 1):
        curses.init_pair(i, c, curses.COLOR_BLACK)
    g = Game(stdscr)
    while True:
        g.screen([
            ("B O M B   D E F U S A L", curses.color_pair(3) | curses.A_BOLD), ("", 0),
            ("You are the only one who can disarm it.", 0),
            ("Every bomb has several modules. Solve them all before time runs out.", 0), ("", 0),
            ("WIRES   cut the right wire (type its number)", 0),
            ("MATH    type the result", 0),
            ("SEQUENCE  type the next number", 0),
            ("BINARY  convert between binary and decimal", 0),
            ("MEMORY  memorize the code before it hides", 0),
            ("UNSCRAMBLE  fix the bomb-themed word", 0), ("", 0),
            ("Wrong answer = 1 strike AND -5 seconds.  3 strikes = BOOM.", curses.color_pair(2)),
            ("Defused modules may get re-armed later. Stay sharp.", curses.color_pair(2)), ("", 0),
            ("Press any key to begin (Ctrl+C quits)", curses.A_BOLD),
        ])
        g.play()


if __name__ == "__main__":
    try:
        curses.wrapper(main)
    except KeyboardInterrupt:
        print("You walked away from the bomb. Brave, or reckless?")
