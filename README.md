<div align="center">

# 💣 BOMB DEFUSAL

### Solve the puzzles. Beat the clock. Don't blow up.

A tense, level-based bomb disposal game that runs entirely in your terminal.

!\[Python](https://img.shields.io/badge/python-3.8%2B-blue?logo=python\&logoColor=white)
!\[Platform](https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey)
!\[Dependencies](https://img.shields.io/badge/dependencies-none-brightgreen)
!\[License](https://img.shields.io/badge/license-MIT-green)

<br>

<img src="screenshot.svg" alt="Bomb Defusal gameplay in a terminal" width="720">

<sub>Illustration of the game screen (Bomb #4: Subway Station).</sub>

</div>

\---

## 🧨 The Story

Someone left a bomb. You are the only one who can disarm it.

Every bomb has several **modules**, and each one is a different puzzle. Solve them all before the timer hits zero. Get one wrong and you lose **5 seconds** and take a **strike**. Three strikes and it goes off.

Each level is a bigger, nastier bomb. How far can you get?

## ✨ Features

* ⏱️ **A big ticking countdown** that turns red and flashes in the last 10 seconds
* 🧩 **6 puzzle types** mixed together on every bomb
* 💥 **Strikes and time penalties**: every mistake costs you twice
* 😈 **Sabotage**: from Bomb #4 on, a defused module can **re-arm** with a brand new puzzle
* 🎮 **7 levels** with more modules and less time, then **endless mode**
* 💣 **ASCII explosion** animation when you fail
* 🏆 **Saved high score** between runs
* 📦 **Zero dependencies**: only Python's standard library

## 🧩 Modules

|Module|What you see|What to do|
|-|-|-|
|**WIRES**|Five colored wires and a rule|Type the number of the wire to cut|
|**MATH**|`7 \* 8 + 3 = ?`|Type the result|
|**SEQUENCE**|`3  6  12  24  ?`|Type the next number|
|**BINARY**|`1101 (binary) = ? (decimal)`|Convert it (either direction)|
|**MEMORY**|A code that hides after 3 seconds|Type the code you memorized|
|**UNSCRAMBLE**|`LRMCTEOIA`-style jumbled bomb words|Type the real word|

### Wire rules (examples)

* Cut the **first** wire whose color appears more than once
* Cut the **last** `RED` wire
* Cut the wire right **after** the first `BLUE` wire

## 📈 Levels

|#|Bomb|Modules|Time|New|
|-|-|:-:|:-:|-|
|1|Training Bomb|2|60s|Wires and math|
|2|Parking Garage|3|75s|Sequences|
|3|Bank Vault|3|60s|Binary|
|4|Subway Station|4|80s|Memory codes and **sabotage**|
|5|Embassy|4|65s|Unscramble|
|6|Stadium|5|85s|Everything at once|
|7|Nuclear Plant|5|65s|No mercy|
|∞|Doomsday|5|shrinking|It keeps getting worse|

## 🚀 Quick Start

### 1\. Clone the repo

```bash
git clone https://github.com/<your-username>/bomb-defusal.git
cd bomb-defusal
```

### 2\. Run it

**macOS / Linux**

```bash
python3 defuse.py
```

**Windows**

```bash
pip install windows-curses
python defuse.py
```

> 💡 Use a terminal window of at least \*\*80 × 24\*\* so all modules fit on screen.

## 🎛️ How to Play

Type your answer at the `>` prompt and press **Enter**.

|You type|What it does|
|-|-|
|`2 13`|Sends answer `13` to **module 2**|
|`13`|Sends `13` to whichever armed module it matches|
|`Backspace`|Fixes a typo|
|`Ctrl + C`|Quits|

Typing the module number first (`2 13`) is the safe way when two modules could have the same answer. Answers are not case sensitive.

## 💀 Rules

* **Wrong answer:** +1 strike and **−5 seconds**
* **3 strikes:** the bomb explodes
* **Timer hits 0:** the bomb explodes
* **Defusing every module** at the same time wins the level

### Scoring

|Source|Points|
|-|-|
|Each defused module|100|
|Each second left on the clock|10|
|**Perfect run** (zero strikes)|+500|

## 🧠 Tips

* Do the **MEMORY** module first. Its code hides after 3 seconds.
* Read the wire rule twice. Wrong wires cost you the most.
* Quick math first, slow puzzles later, so you bank time on easy ones.
* Late in a level, don't guess. A wrong answer costs 5 seconds and a strike.

## 🔧 Make It Harder (or Easier)

Everything is in the `LEVELS` table at the top of `defuse.py`:

```python
# name, flavour, modules, seconds, kinds, rearm\_events
("SUBWAY STATION", "Rush hour.", 4, 80, \["wires", "math", "sequence", "binary", "memory"], True),
```

|Setting|Meaning|
|-|-|
|`modules`|How many puzzles are on the bomb|
|`seconds`|Starting time on the clock|
|`kinds`|Which module types can appear|
|`rearm\_events`|`True` turns on sabotage|

You can also change `PENALTY` (seconds lost per mistake) and `MAX\_STRIKES` near the top of the file, or add words to `BOMB\_WORDS`.

## 🗺️ Roadmap

* \[ ] More module types (Simon Says, Morse code, cut-the-cable maze)
* \[ ] Power-ups (freeze the clock, remove a strike)
* \[ ] Daily challenge bomb with the same puzzles for everyone
* \[ ] Sound effects
* \[ ] Two-player mode: one reads clues, one types

## 🤝 Contributing

Ideas and pull requests are welcome. Fork the repo, create a branch, and open a PR. A new module type is easy to add: write a `\_make\_<name>` method in the `Module` class, then add the name to a level's `kinds`.

## 📄 License

Released under the [MIT License](LICENSE).

\---

<div align="center">

**Think you can defuse the Nuclear Plant?** ⭐ Star the repo if you did.

</div>

