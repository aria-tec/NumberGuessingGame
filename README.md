# 🎯 Number Guessing Game

A polished, feature-packed command-line Number Guessing Game implemented in pure Python 3 using only the standard library. Based on the [roadmap.sh Number Guessing Game project specification](https://roadmap.sh/projects/number-guessing-game).

---

## 📖 Table of Contents

- [Overview](#-overview)
- [Key Features](#-key-features)
- [Architecture & Project Structure](#-architecture--project-structure)
- [Prerequisites & Installation](#-prerequisites--installation)
- [How to Play](#-how-to-play)
  - [Starting the Game](#starting-the-game)
  - [Menu Options](#menu-options)
  - [Difficulty Levels](#difficulty-levels)
  - [In-Game Controls](#in-game-controls)
  - [Progressive Hint System](#progressive-hint-system)
- [High Scores & Leaderboard](#-high-scores--leaderboard)
- [Testing & Quality Assurance](#-testing--quality-assurance)
- [Design Highlights & Robustness](#-design-highlights--robustness)

---

## 🌟 Overview

The computer generates a random secret integer between **1 and 100**. Your objective is to deduce the secret number within a limited number of chances dictated by your selected difficulty level. 

With every guess, the engine provides directional feedback (whether the secret number is greater or smaller). If you find yourself stuck, you can request progressive mathematical clues without losing your attempt count!

---

## ✨ Key Features

- **3 Difficulty Tiers**: Choose between *Easy* (10 chances), *Medium* (5 chances), and *Hard* (3 chances).
- **Directional Feedback**: Instant clues telling you if the target number is `greater than` or `less than` your guess.
- **Progressive 4-Stage Hint Engine**:
  1. **Parity**: Reveals whether the number is `EVEN` or `ODD`.
  2. **Divisibility / Prime**: Identifies prime numbers or highlights largest non-trivial divisor factors.
  3. **Range Bracket**: Clamps a narrowed 20-number window around the target.
  4. **Digit Sum**: Calculates the exact sum of the target digits.
- **Stopwatch Round Timer**: Accurately measures round completion time down to hundredths of a second.
- **Persistent High Scores & Speed Records**: Records fewest attempts and best completion times per difficulty in a local JSON storage (`.high_scores.json`).
- **Input Validation & Resilience**:
  - Out-of-bounds numbers (`< 1` or `> 100`) and non-numeric inputs do **not** cost an attempt.
  - Duplicate guesses are recognized without penalizing chances.
  - Graceful handling of `Ctrl+C` (`KeyboardInterrupt`) and `Ctrl+D` (`EOFError`).
- **Round Forfeit & Replay Loop**: Quit a round early with `q` to view the secret number, or play multiple rounds seamlessly.
- **Zero External Dependencies**: Runs entirely on standard Python 3.8+.

---

## 🏗 Architecture & Project Structure

The project adheres to clean separation of concerns:

```
NumberGuessingGame/
├── main.py              # CLI presentation, input loop, menu management, UX
├── game.py              # Core game mechanics, GameSession, Difficulty, HintManager
├── scores.py            # HighScoreManager, JSON persistence, ASCII leaderboard formatting
├── tests/               # Comprehensive automated unittest suite (58 tests)
│   ├── test_game.py     # Core engine, hint progression, boundaries, game session tests
│   ├── test_scores.py   # High scores persistence, edge cases, corrupted JSON recovery
│   └── test_main.py     # CLI menus, interactive round simulations, E2E playthrough
└── README.md            # Project documentation and user manual
```

### Core Classes & Data Models

| Module | Component | Description |
| :--- | :--- | :--- |
| `game.py` | `Difficulty` | Enum defining attempt counts (`Easy`: 10, `Medium`: 5, `Hard`: 3) and fuzzy string/numeric parser. |
| `game.py` | `GuessStatus` | Enum covering outcome states (`CORRECT`, `TOO_HIGH`, `TOO_LOW`, `ALREADY_GUESSED`, `INVALID_RANGE`, `GAME_OVER`). |
| `game.py` | `GuessResult` | Dataclass returning status, formatted message, attempts used/left, and elapsed time. |
| `game.py` | `HintManager` | Pure class providing progressive mathematical hints (parity, primes/factors, range, digit sum). |
| `game.py` | `GameSession` | State machine encapsulating single round lifecycle, timer, guess history, and hint index. |
| `scores.py` | `HighScoreManager` | Manages persistent high score storage (`.high_scores.json`), tiebreakers, and leaderboard rendering. |
| `main.py` | `play_round()` / `main()` | CLI loops handling user interaction, menu navigation, input sanitization, and display formatting. |

---

## 🚀 Prerequisites & Installation

### Requirements
- **Python 3.8+**

No third-party packages or virtual environment installations are required.

### Setup
Clone or navigate to the project directory:

```bash
cd /path/to/NumberGuessingGame
```

---

## 🎮 How to Play

### Starting the Game

Run the main application entry point:

```bash
python3 main.py
```

### Menu Options

Upon launch, you will be greeted with the main menu:

```
╔══════════════════════════════════════════════════════════════╗
║             🎯 WELCOME TO THE NUMBER GUESSING GAME 🎯        ║
╚══════════════════════════════════════════════════════════════╝
I'm thinking of a number between 1 and 100.
Try to guess it within the allowed chances for your chosen difficulty!
Type 'h' during any round for a helpful hint.
Type 'q' anytime to forfeit the current round.


------------------ MAIN MENU ------------------
1. Play Game
2. View High Scores
3. Reset High Scores
4. View Rules
5. Exit
```

### Difficulty Levels

When starting a game (Option 1), choose your challenge level:

| Level | Chances | Description |
| :--- | :---: | :--- |
| **1. Easy** | **10** | Recommended for beginners; ample room for binary search strategies. |
| **2. Medium** | **5** | Moderate challenge; requires efficient guesses and strategic hints. |
| **3. Hard** | **3** | Expert mode; highly constrained guesses requiring smart deductions. |

You can input `1`, `2`, `3` or text such as `easy`, `medium`, `hard`.

### In-Game Controls

During an active round, you can type:
- Any number between `1` and `100` to submit a guess.
- `h` or `hint` to receive a progressive hint without using up an attempt.
- `q` or `quit` to forfeit the current round and reveal the secret number.

### Progressive Hint System

Hints unlock sequentially each time you type `h`:

```
💡 [Hint 1/4] The number is ODD.
💡 [Hint 2/4] The number is a prime number.
💡 [Hint 3/4] The number is between 15 and 35.
💡 [Hint 4/4] The sum of the digits is 5.
```

---

## 🏆 High Scores & Leaderboard

The game automatically tracks your personal bests per difficulty level:
- **Primary Metric**: Fewest attempts taken to solve the number.
- **Secondary Metric (Tiebreaker)**: Fastest completion time in seconds.

Select **Option 2** from the main menu to view the leaderboard:

```
============================================================
                   🏆 HIGH SCORES LEADERBOARD              
============================================================
Difficulty   | Fewest Attempts    | Best Time    | Date Achieved      
------------------------------------------------------------
Easy         | 3                  | 6.42s        | 2026-08-18 09:30:15
Medium       | 4                  | 11.20s       | 2026-08-18 09:35:40
Hard         | --                 | --           | --                 
============================================================
```

To clear saved scores, select **Option 3** (*Reset High Scores*) and confirm with `y`.

---

## 🧪 Testing & Quality Assurance

The project comes with a comprehensive automated test suite testing model logic, session state transitions, progressive hints, persistent storage, menu actions, round lifecycles, and edge case recovery.

### Run All Tests

To run the entire test suite with verbose output:

```bash
python3 -m unittest discover tests -v
```

### Test Suite Breakdown

- **`tests/test_game.py`** (19 tests):
  - Difficulty models, properties, and fuzzy string parsing.
  - Guess evaluations (`CORRECT`, `TOO_HIGH`, `TOO_LOW`, `INVALID_RANGE`, `ALREADY_GUESSED`, `GAME_OVER`).
  - Timer precision and session lifecycle.
  - Full Hint Manager progression (parity, primes, factor divisibility, clamped range limits, digit sums, edge cases like 1).
- **`tests/test_scores.py`** (9 tests):
  - Score recording (new fewest attempts record, fastest time tiebreaker, non-record preservation).
  - Corrupted JSON and non-dict payload recovery.
  - ASCII table generation and score reset.
- **`tests/test_main.py`** (30 tests):
  - Interactive difficulty selection prompts.
  - Round play flows (first-try win, multi-guess win, losses, hints, forfeits, invalid inputs, interrupt handling).
  - Main menu navigation, rules display, high scores integration, and replay loops.
  - Complete end-to-end game playthrough simulation.

---

## 🛡 Design Highlights & Robustness

1. **Defensive Storage & Fault Tolerance**: If `.high_scores.json` is missing, damaged, or contains corrupted JSON / invalid structures, `HighScoreManager` automatically restores default data without throwing unhandled exceptions.
2. **Safe Input Sanitization**: All user prompts cleanly handle whitespace trimming, case-insensitivity, non-integer inputs, empty lines, and interrupt signals (`KeyboardInterrupt` / `EOFError`).
3. **Deterministic Testing**: `GameSession` supports dependency injection of `target_number`, enabling 100% predictable unit and integration testing without mocking `random.randint` across every test.
4. **Clean Code Architecture**: Domain logic in `game.py` has zero dependency on terminal I/O (`print`/`input`), allowing future reuse across Web, GUI, or API frontends.

---

**Enjoy the game and happy guessing!** 🚀
