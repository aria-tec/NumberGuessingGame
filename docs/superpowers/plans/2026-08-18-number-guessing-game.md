# Number Guessing Game Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a robust, interactive CLI-based Number Guessing Game in Python with difficulty levels, dynamic hints, round timer, high scores persistence, and multi-round replayability.

**Architecture:** A modular Python standard library CLI application. Separates pure game logic (`game.py`) and high-score persistence (`scores.py`) from console presentation and interactive menus (`main.py`), with comprehensive automated unit testing in `tests/`.

**Tech Stack:** Python 3 (Standard library only: `random`, `time`, `json`, `os`, `dataclasses`, `enum`, `unittest`).

**Spec:** [docs/superpowers/specs/2026-08-18-number-guessing-game-design.md](file:///Users/arias/Documents/antigravity/roadmap-general-project/NumberGuessingGame/docs/superpowers/specs/2026-08-18-number-guessing-game-design.md)

## Global Constraints
- Target number is an integer between 1 and 100 inclusive.
- Difficulty levels: Easy (10 chances), Medium (5 chances), Hard (3 chances).
- Feedback on incorrect guesses specifies whether secret number is greater or less than the guess.
- Must support multi-round play, timer, hint system, and persistent high scores.
- Zero third-party dependencies (Python standard library only).
- Graceful handling of invalid inputs and interrupt signals (Ctrl+C / Ctrl+D).

---

### Task 1: Core Game Models, Enums & GameSession Initialization

**Files:**
- Create: `game.py`
- Test: `tests/test_game.py`

**Interfaces:**
- Produces:
  - `Difficulty(Enum)` with `EASY`, `MEDIUM`, `HARD`, methods `attempts`, `display_name`, `from_choice(str) -> Optional[Difficulty]`
  - `GuessStatus(Enum)` with `CORRECT`, `TOO_HIGH`, `TOO_LOW`, `ALREADY_GUESSED`, `INVALID_RANGE`, `GAME_OVER`
  - `GuessResult(Dataclass)` with `status: GuessStatus`, `message: str`, `attempts_used: int`, `attempts_left: int`, `elapsed_time: float`
  - `GameSession.__init__(difficulty: Difficulty, target_number: Optional[int] = None)`

- [ ] **Step 1: Write the failing tests for Difficulty, GuessStatus, and GameSession init**

```python
# tests/test_game.py
import unittest
from game import Difficulty, GuessStatus, GuessResult, GameSession

class TestGameModelsAndInit(unittest.TestCase):
    def test_difficulty_properties(self):
        self.assertEqual(Difficulty.EASY.attempts, 10)
        self.assertEqual(Difficulty.MEDIUM.attempts, 5)
        self.assertEqual(Difficulty.HARD.attempts, 3)

    def test_difficulty_from_choice(self):
        self.assertEqual(Difficulty.from_choice("1"), Difficulty.EASY)
        self.assertEqual(Difficulty.from_choice("easy"), Difficulty.EASY)
        self.assertEqual(Difficulty.from_choice("2"), Difficulty.MEDIUM)
        self.assertEqual(Difficulty.from_choice("3"), Difficulty.HARD)
        self.assertIsNone(Difficulty.from_choice("invalid"))

    def test_gamesession_initialization(self):
        session = GameSession(Difficulty.MEDIUM, target_number=42)
        self.assertEqual(session.target_number, 42)
        self.assertEqual(session.difficulty, Difficulty.MEDIUM)
        self.assertEqual(session.attempts_used, 0)
        self.assertEqual(session.attempts_left, 5)
        self.assertFalse(session.is_over())
        self.assertFalse(session.is_won())

if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 -m unittest tests/test_game.py`
Expected: FAIL with `ModuleNotFoundError: No module named 'game'`

- [ ] **Step 3: Implement Difficulty, GuessStatus, GuessResult, and GameSession init in `game.py`**

```python
# game.py
from enum import Enum
from dataclasses import dataclass
from typing import Optional, List
import random
import time

class Difficulty(Enum):
    EASY = ("Easy", 10)
    MEDIUM = ("Medium", 5)
    HARD = ("Hard", 3)

    def __init__(self, display_name: str, attempts: int):
        self._display_name = display_name
        self._attempts = attempts

    @property
    def display_name(self) -> str:
        return self._display_name

    @property
    def attempts(self) -> int:
        return self._attempts

    @classmethod
    def from_choice(cls, choice: str) -> Optional['Difficulty']:
        cleaned = choice.strip().lower()
        mapping = {
            "1": cls.EASY,
            "easy": cls.EASY,
            "2": cls.MEDIUM,
            "medium": cls.MEDIUM,
            "3": cls.HARD,
            "hard": cls.HARD,
        }
        return mapping.get(cleaned)


class GuessStatus(Enum):
    CORRECT = "correct"
    TOO_HIGH = "too_high"
    TOO_LOW = "too_low"
    ALREADY_GUESSED = "already_guessed"
    INVALID_RANGE = "invalid_range"
    GAME_OVER = "game_over"


@dataclass
class GuessResult:
    status: GuessStatus
    message: str
    attempts_used: int
    attempts_left: int
    elapsed_time: float


class GameSession:
    def __init__(self, difficulty: Difficulty, target_number: Optional[int] = None):
        self.difficulty = difficulty
        self.target_number = target_number if target_number is not None else random.randint(1, 100)
        self.attempts_used = 0
        self.guess_history: List[int] = []
        self._won = False
        self._start_time = time.time()
        self._end_time: Optional[float] = None

    @property
    def attempts_left(self) -> int:
        return max(0, self.difficulty.attempts - self.attempts_used)

    def is_won(self) -> bool:
        return self._won

    def is_over(self) -> bool:
        return self._won or self.attempts_left == 0

    def get_elapsed_time(self) -> float:
        if self._end_time is not None:
            return round(self._end_time - self._start_time, 2)
        return round(time.time() - self._start_time, 2)
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python3 -m unittest tests/test_game.py`
Expected: PASS (3 tests ran)

---

### Task 2: Guess Evaluation, Range Validation & State Flow

**Files:**
- Modify: `game.py`
- Modify: `tests/test_game.py`

**Interfaces:**
- Consumes: `GameSession`, `Difficulty`, `GuessStatus`, `GuessResult`
- Produces: `GameSession.guess(number: int) -> GuessResult`

- [ ] **Step 1: Write the failing tests for `GameSession.guess`**

Add to `tests/test_game.py`:
```python
    def test_guess_too_high_and_too_low(self):
        session = GameSession(Difficulty.MEDIUM, target_number=50)
        res1 = session.guess(75)
        self.assertEqual(res1.status, GuessStatus.TOO_HIGH)
        self.assertEqual(session.attempts_used, 1)
        self.assertEqual(session.attempts_left, 4)
        self.assertIn("less than 75", res1.message)

        res2 = session.guess(25)
        self.assertEqual(res2.status, GuessStatus.TOO_LOW)
        self.assertEqual(session.attempts_used, 2)
        self.assertEqual(session.attempts_left, 3)
        self.assertIn("greater than 25", res2.message)

    def test_guess_correct(self):
        session = GameSession(Difficulty.MEDIUM, target_number=50)
        res = session.guess(50)
        self.assertEqual(res.status, GuessStatus.CORRECT)
        self.assertTrue(session.is_won())
        self.assertTrue(session.is_over())
        self.assertEqual(session.attempts_used, 1)
        self.assertIn("Congratulations!", res.message)

    def test_guess_out_of_range(self):
        session = GameSession(Difficulty.MEDIUM, target_number=50)
        res = session.guess(150)
        self.assertEqual(res.status, GuessStatus.INVALID_RANGE)
        self.assertEqual(session.attempts_used, 0)
        self.assertEqual(session.attempts_left, 5)

    def test_guess_already_guessed(self):
        session = GameSession(Difficulty.MEDIUM, target_number=50)
        session.guess(25)
        res = session.guess(25)
        self.assertEqual(res.status, GuessStatus.ALREADY_GUESSED)
        self.assertEqual(session.attempts_used, 1)
        self.assertEqual(session.attempts_left, 4)

    def test_game_over_on_exhaustion(self):
        session = GameSession(Difficulty.HARD, target_number=50) # 3 attempts
        session.guess(10)
        session.guess(20)
        res3 = session.guess(30)
        self.assertEqual(res3.status, GuessStatus.GAME_OVER)
        self.assertFalse(session.is_won())
        self.assertTrue(session.is_over())
        self.assertEqual(session.attempts_left, 0)
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 -m unittest tests/test_game.py`
Expected: FAIL with `AttributeError: 'GameSession' object has no attribute 'guess'`

- [ ] **Step 3: Implement `GameSession.guess` in `game.py`**

```python
    def guess(self, number: int) -> GuessResult:
        if self.is_over():
            return GuessResult(
                status=GuessStatus.GAME_OVER,
                message=f"Game is already over. Secret number was {self.target_number}.",
                attempts_used=self.attempts_used,
                attempts_left=self.attempts_left,
                elapsed_time=self.get_elapsed_time(),
            )

        if number < 1 or number > 100:
            return GuessResult(
                status=GuessStatus.INVALID_RANGE,
                message="Invalid guess! Number must be between 1 and 100.",
                attempts_used=self.attempts_used,
                attempts_left=self.attempts_left,
                elapsed_time=self.get_elapsed_time(),
            )

        if number in self.guess_history:
            return GuessResult(
                status=GuessStatus.ALREADY_GUESSED,
                message=f"You already guessed {number}! Try a different number.",
                attempts_used=self.attempts_used,
                attempts_left=self.attempts_left,
                elapsed_time=self.get_elapsed_time(),
            )

        self.guess_history.append(number)
        self.attempts_used += 1

        if number == self.target_number:
            self._won = True
            self._end_time = time.time()
            return GuessResult(
                status=GuessStatus.CORRECT,
                message=f"Congratulations! You guessed the correct number in {self.attempts_used} attempts.",
                attempts_used=self.attempts_used,
                attempts_left=self.attempts_left,
                elapsed_time=self.get_elapsed_time(),
            )

        if self.attempts_left == 0:
            self._end_time = time.time()
            return GuessResult(
                status=GuessStatus.GAME_OVER,
                message=f"Game Over! You ran out of chances. The secret number was {self.target_number}.",
                attempts_used=self.attempts_used,
                attempts_left=0,
                elapsed_time=self.get_elapsed_time(),
            )

        if number > self.target_number:
            return GuessResult(
                status=GuessStatus.TOO_HIGH,
                message=f"Incorrect! The number is less than {number}.",
                attempts_used=self.attempts_used,
                attempts_left=self.attempts_left,
                elapsed_time=self.get_elapsed_time(),
            )
        else:
            return GuessResult(
                status=GuessStatus.TOO_LOW,
                message=f"Incorrect! The number is greater than {number}.",
                attempts_used=self.attempts_used,
                attempts_left=self.attempts_left,
                elapsed_time=self.get_elapsed_time(),
            )
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python3 -m unittest tests/test_game.py`
Expected: PASS (8 tests ran)

---

### Task 3: Hint Generation System

**Files:**
- Modify: `game.py`
- Modify: `tests/test_game.py`

**Interfaces:**
- Consumes: `target_number: int`, `hint_index: int`
- Produces: `HintManager.get_hint(target: int, hint_step: int) -> str`, `GameSession.get_hint() -> str`

- [ ] **Step 1: Write the failing tests for HintManager and GameSession.get_hint**

Add to `tests/test_game.py`:
```python
    def test_hint_generation_progression(self):
        session = GameSession(Difficulty.EASY, target_number=36)
        hint1 = session.get_hint()
        self.assertIn("EVEN", hint1)

        hint2 = session.get_hint()
        # 36 is divisible by 2, 3, 4, 6, 9, 12, 18
        self.assertTrue("multiple of" in hint2 or "divisible by" in hint2)

        hint3 = session.get_hint()
        # Range clue
        self.assertIn("between", hint3)

        hint4 = session.get_hint()
        # Digit sum of 36 is 9
        self.assertIn("sum of the digits is 9", hint4)

    def test_hint_odd_and_prime(self):
        session = GameSession(Difficulty.EASY, target_number=17)
        hint1 = session.get_hint()
        self.assertIn("ODD", hint1)
        hint2 = session.get_hint()
        self.assertIn("prime number", hint2)
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 -m unittest tests/test_game.py`
Expected: FAIL with `AttributeError: 'GameSession' object has no attribute 'get_hint'`

- [ ] **Step 3: Implement `HintManager` and `GameSession.get_hint` in `game.py`**

```python
class HintManager:
    @staticmethod
    def is_prime(n: int) -> bool:
        if n < 2:
            return False
        for i in range(2, int(n ** 0.5) + 1):
            if n % i == 0:
                return False
        return True

    @classmethod
    def get_hint(cls, target: int, step: int) -> str:
        if step == 0:
            parity = "EVEN" if target % 2 == 0 else "ODD"
            return f"💡 [Hint 1/4] The number is {parity}."
        elif step == 1:
            if cls.is_prime(target):
                return "💡 [Hint 2/4] The number is a prime number."
            # Find largest non-trivial divisor among 10, 9, 8, 7, 6, 5, 4, 3
            for factor in [10, 9, 8, 7, 6, 5, 4, 3]:
                if target % factor == 0:
                    return f"💡 [Hint 2/4] The number is a multiple of {factor}."
            return "💡 [Hint 2/4] The number is divisible by 2."
        elif step == 2:
            low = max(1, target - 10)
            high = min(100, target + 10)
            return f"💡 [Hint 3/4] The number is between {low} and {high}."
        else:
            digit_sum = sum(int(d) for d in str(target))
            return f"💡 [Hint 4/4] The sum of the digits is {digit_sum}."
```

And in `GameSession`:
```python
    # In __init__:
    self._hint_count = 0

    def get_hint(self) -> str:
        hint = HintManager.get_hint(self.target_number, self._hint_count)
        self._hint_count += 1
        return hint
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python3 -m unittest tests/test_game.py`
Expected: PASS (10 tests ran)

---

### Task 4: High Score Persistence & Scoring Manager

**Files:**
- Create: `scores.py`
- Create: `tests/test_scores.py`

**Interfaces:**
- Produces:
  - `HighScoreManager(filepath: Optional[str])`
  - `load_scores() -> dict`
  - `record_score(difficulty: str, attempts: int, elapsed_time: float) -> Tuple[bool, bool]`
  - `get_scores_table() -> str`
  - `reset_scores() -> None`

- [ ] **Step 1: Write the failing tests for HighScoreManager**

```python
# tests/test_scores.py
import unittest
import os
import tempfile
import json
from scores import HighScoreManager

class TestHighScoreManager(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.filepath = os.path.join(self.temp_dir.name, "high_scores.json")
        self.manager = HighScoreManager(filepath=self.filepath)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_default_scores_structure(self):
        scores = self.manager.load_scores()
        self.assertIn("Easy", scores)
        self.assertIn("Medium", scores)
        self.assertIn("Hard", scores)
        self.assertIsNone(scores["Easy"]["fewest_attempts"])

    def test_record_new_high_score(self):
        is_new_att, is_new_time = self.manager.record_score("Medium", attempts=3, elapsed_time=12.5)
        self.assertTrue(is_new_att)
        self.assertTrue(is_new_time)

        scores = self.manager.load_scores()
        self.assertEqual(scores["Medium"]["fewest_attempts"], 3)
        self.assertEqual(scores["Medium"]["best_time_seconds"], 12.5)

    def test_record_tie_attempts_better_time(self):
        self.manager.record_score("Easy", attempts=4, elapsed_time=15.0)
        is_new_att, is_new_time = self.manager.record_score("Easy", attempts=4, elapsed_time=10.0)
        self.assertFalse(is_new_att)
        self.assertTrue(is_new_time)

        scores = self.manager.load_scores()
        self.assertEqual(scores["Easy"]["best_time_seconds"], 10.0)

    def test_record_worse_score_no_update(self):
        self.manager.record_score("Hard", attempts=2, elapsed_time=5.0)
        is_new_att, is_new_time = self.manager.record_score("Hard", attempts=3, elapsed_time=4.0)
        self.assertFalse(is_new_att)
        self.assertFalse(is_new_time)

        scores = self.manager.load_scores()
        self.assertEqual(scores["Hard"]["fewest_attempts"], 2)

    def test_scores_table_formatting(self):
        self.manager.record_score("Easy", attempts=2, elapsed_time=6.45)
        table = self.manager.get_scores_table()
        self.assertIn("Easy", table)
        self.assertIn("2", table)
        self.assertIn("6.45s", table)

if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 -m unittest tests/test_scores.py`
Expected: FAIL with `ModuleNotFoundError: No module named 'scores'`

- [ ] **Step 3: Implement `HighScoreManager` in `scores.py`**

```python
# scores.py
import json
import os
from typing import Dict, Any, Tuple, Optional
from datetime import datetime

DEFAULT_SCORES_FILE = os.path.join(os.path.dirname(__file__), ".high_scores.json")

class HighScoreManager:
    def __init__(self, filepath: Optional[str] = None):
        self.filepath = filepath or DEFAULT_SCORES_FILE

    def _get_default_structure(self) -> Dict[str, Dict[str, Any]]:
        return {
            "Easy": {"fewest_attempts": None, "best_time_seconds": None, "date": None},
            "Medium": {"fewest_attempts": None, "best_time_seconds": None, "date": None},
            "Hard": {"fewest_attempts": None, "best_time_seconds": None, "date": None},
        }

    def load_scores(self) -> Dict[str, Dict[str, Any]]:
        if not os.path.exists(self.filepath):
            return self._get_default_structure()
        try:
            with open(self.filepath, "r", encoding="utf-8") as f:
                data = json.load(f)
                defaults = self._get_default_structure()
                for diff in defaults:
                    if diff not in data:
                        data[diff] = defaults[diff]
                return data
        except (json.JSONDecodeError, OSError):
            return self._get_default_structure()

    def save_scores(self, scores: Dict[str, Dict[str, Any]]) -> bool:
        try:
            with open(self.filepath, "w", encoding="utf-8") as f:
                json.dump(scores, f, indent=2)
            return True
        except OSError:
            return False

    def record_score(self, difficulty: str, attempts: int, elapsed_time: float) -> Tuple[bool, bool]:
        scores = self.load_scores()
        if difficulty not in scores:
            scores[difficulty] = {"fewest_attempts": None, "best_time_seconds": None, "date": None}

        current = scores[difficulty]
        is_new_attempts = False
        is_new_time = False

        if current["fewest_attempts"] is None or attempts < current["fewest_attempts"]:
            is_new_attempts = True
            is_new_time = True
            current["fewest_attempts"] = attempts
            current["best_time_seconds"] = elapsed_time
            current["date"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        elif attempts == current["fewest_attempts"]:
            if current["best_time_seconds"] is None or elapsed_time < current["best_time_seconds"]:
                is_new_time = True
                current["best_time_seconds"] = elapsed_time
                current["date"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        if is_new_attempts or is_new_time:
            self.save_scores(scores)

        return is_new_attempts, is_new_time

    def reset_scores(self) -> bool:
        return self.save_scores(self._get_default_structure())

    def get_scores_table(self) -> str:
        scores = self.load_scores()
        lines = [
            "============================================================",
            "                   🏆 HIGH SCORES LEADERBOARD              ",
            "============================================================",
            f"{'Difficulty':<12} | {'Fewest Attempts':<18} | {'Best Time':<12} | {'Date Achieved':<19}",
            "------------------------------------------------------------",
        ]
        for diff, data in scores.items():
            att = str(data["fewest_attempts"]) if data["fewest_attempts"] is not None else "--"
            time_str = f"{data['best_time_seconds']:.2f}s" if data["best_time_seconds"] is not None else "--"
            date_str = str(data["date"]) if data["date"] is not None else "--"
            lines.append(f"{diff:<12} | {att:<18} | {time_str:<12} | {date_str:<19}")
        lines.append("============================================================")
        return "\n".join(lines)
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python3 -m unittest tests/test_scores.py`
Expected: PASS (5 tests ran)

---

### Task 5: Interactive CLI Presentation & Game Controller (`main.py`)

**Files:**
- Create: `main.py`
- Test: Manual execution + mock CLI input runner

**Interfaces:**
- Consumes: `game.py` (`GameSession`, `Difficulty`, `GuessStatus`), `scores.py` (`HighScoreManager`)
- Produces: CLI interface executable with `python3 main.py`

- [ ] **Step 1: Write `main.py` with complete game loop and menu management**

```python
# main.py
import sys
from game import GameSession, Difficulty, GuessStatus
from scores import HighScoreManager

BANNER = """
╔══════════════════════════════════════════════════════════════╗
║             🎯 WELCOME TO THE NUMBER GUESSING GAME 🎯        ║
╚══════════════════════════════════════════════════════════════╝
I'm thinking of a number between 1 and 100.
Try to guess it within the allowed chances for your chosen difficulty!
Type 'h' during any round for a helpful hint.
Type 'q' anytime to forfeit the current round.
"""

def prompt_difficulty() -> Difficulty:
    print("\nPlease select the difficulty level:")
    print("  1. Easy   (10 chances)")
    print("  2. Medium (5 chances)")
    print("  3. Hard   (3 chances)")
    while True:
        try:
            choice = input("\nEnter your choice (1-3): ").strip()
            diff = Difficulty.from_choice(choice)
            if diff:
                return diff
            print("❌ Invalid selection. Please enter 1, 2, or 3.")
        except (KeyboardInterrupt, EOFError):
            print("\nExiting...")
            sys.exit(0)

def play_round(score_manager: HighScoreManager) -> None:
    difficulty = prompt_difficulty()
    session = GameSession(difficulty)

    print(f"\nGreat! You have selected the {difficulty.display_name} difficulty level ({difficulty.attempts} chances).")
    print("Let's start the game!")

    while not session.is_over():
        try:
            user_input = input("\nEnter your guess (or 'h' for hint, 'q' to quit): ").strip()
            if not user_input:
                continue

            if user_input.lower() in ('q', 'quit'):
                print(f"\n🏳️ You forfeited the round! The secret number was {session.target_number}.")
                return

            if user_input.lower() in ('h', 'hint'):
                hint = session.get_hint()
                print(hint)
                continue

            try:
                guess_val = int(user_input)
            except ValueError:
                print("❌ Invalid input! Please enter a whole number between 1 and 100 (or 'h' / 'q').")
                continue

            result = session.guess(guess_val)
            print(result.message)

            if result.status == GuessStatus.CORRECT:
                print(f"⏱  Time taken: {result.elapsed_time:.2f} seconds.")
                new_att, new_time = score_manager.record_score(
                    difficulty.display_name,
                    result.attempts_used,
                    result.elapsed_time
                )
                if new_att:
                    print(f"🏆 NEW HIGH SCORE! Fewest attempts for {difficulty.display_name}: {result.attempts_used} attempts!")
                elif new_time:
                    print(f"⚡ NEW SPEED RECORD for {difficulty.display_name}: {result.elapsed_time:.2f} seconds!")
                break
            elif result.status in (GuessStatus.TOO_HIGH, GuessStatus.TOO_LOW):
                print(f"   Remaining chances: {result.attempts_left}")

        except (KeyboardInterrupt, EOFError):
            print(f"\n\nRound interrupted. The secret number was {session.target_number}.")
            return

def show_rules() -> None:
    print("""
============================================================
                       📜 HOW TO PLAY
============================================================
1. The computer selects a random number between 1 and 100.
2. Select your difficulty level:
   - Easy: 10 attempts
   - Medium: 5 attempts
   - Hard: 3 attempts
3. On every guess, you'll be told if the target is HIGHER or LOWER.
4. Stuck? Enter 'h' to get progressive hints:
   - Hint 1: Even or Odd
   - Hint 2: Divisibility factor or prime
   - Hint 3: Narrowed 20-number range
   - Hint 4: Sum of digits
5. Guess the number before running out of attempts to win!
6. Best scores (fewest attempts & fastest times) are saved.
============================================================
""")

def main() -> None:
    score_manager = HighScoreManager()
    print(BANNER)

    while True:
        try:
            print("\n------------------ MAIN MENU ------------------")
            print("1. Play Game")
            print("2. View High Scores")
            print("3. Reset High Scores")
            print("4. View Rules")
            print("5. Exit")
            choice = input("\nSelect an option (1-5): ").strip()

            if choice == "1":
                while True:
                    play_round(score_manager)
                    try:
                        again = input("\nWould you like to play again? (y/n): ").strip().lower()
                        if again not in ('y', 'yes'):
                            break
                    except (KeyboardInterrupt, EOFError):
                        break
            elif choice == "2":
                print("\n" + score_manager.get_scores_table())
            elif choice == "3":
                confirm = input("\nAre you sure you want to reset all high scores? (y/n): ").strip().lower()
                if confirm in ('y', 'yes'):
                    score_manager.reset_scores()
                    print("✅ High scores have been reset.")
            elif choice == "4":
                show_rules()
            elif choice in ("5", "q", "exit", "quit"):
                print("\nThanks for playing Number Guessing Game! Goodbye! 👋\n")
                break
            else:
                print("❌ Invalid choice. Please choose 1, 2, 3, 4, or 5.")
        except (KeyboardInterrupt, EOFError):
            print("\n\nThanks for playing Number Guessing Game! Goodbye! 👋\n")
            break

if __name__ == "__main__":
    main()
```

- [ ] **Step 2: Run CLI import and syntax validation**

Run: `python3 -c "import main; print('main imports cleanly')"`
Expected: Output `main imports cleanly`

---

### Task 6: Documentation, Tests Verification & E2E Validation

**Files:**
- Create: `README.md`
- Run: Complete test discovery suite

- [ ] **Step 1: Write comprehensive `README.md`**

Document gameplay instructions, difficulty options, features (hints, timer, scores), execution command `python3 main.py`, and test running command `python3 -m unittest discover tests`.

- [ ] **Step 2: Run full unit test suite**

Run: `python3 -m unittest discover tests -v`
Expected: All tests pass (15+ assertions).

- [ ] **Step 3: Run interactive CLI test in background or script**

Verify startup, help, difficulty selection, high score board, and clean exit.
