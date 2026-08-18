# Number Guessing Game - System Design Specification

- **Date:** 2026-08-18
- **Status:** Approved
- **Language & Runtime:** Python 3 (Standard Library Only)

## 1. Overview
A feature-rich, command-line Number Guessing Game where the computer selects a random secret number between 1 and 100, and the player attempts to guess it within a limited number of attempts determined by difficulty level. 

The game includes full support for:
1. Difficulty selection (Easy, Medium, Hard).
2. Clue/Feedback on every guess (greater than / less than target).
3. Hint system providing contextual clues without revealing the secret number.
4. Game timer calculating duration down to hundredths of a second.
5. Persistent high score tracking (fewest attempts and fastest time per difficulty).
6. Multi-round replayability and seamless exit handling.
7. Comprehensive input validation and test suite.

---

## 2. Architecture & File Structure

```
NumberGuessingGame/
├── main.py              # CLI Entry point, interactive menu, input loops, console UI formatting
├── game.py              # Core engine: GameSession, Difficulty, GuessResult, HintManager, Timer
├── scores.py            # HighScoreManager: JSON persistence for best attempts/time
├── tests/
│   ├── __init__.py
│   ├── test_game.py     # Unit tests for core engine, guess evaluation, hints, difficulty
│   └── test_scores.py   # Unit tests for persistence, high score updates, edge cases
└── README.md            # User manual, gameplay rules, execution instructions, and test guide
```

---

## 3. Detailed Component Specifications

### 3.1 `game.py` (Core Engine)

#### Data Models & Enums
- **`Difficulty` (Enum)**:
  - `EASY`: `attempts = 10`, `display_name = "Easy"`
  - `MEDIUM`: `attempts = 5`, `display_name = "Medium"`
  - `HARD`: `attempts = 3`, `display_name = "Hard"`
  - Helper `from_choice(choice: str) -> Optional[Difficulty]` to parse user input `1`, `2`, `3` or names.

- **`GuessStatus` (Enum)**:
  - `CORRECT`: User guessed the exact secret number.
  - `TOO_HIGH`: User's guess is greater than the secret number.
  - `TOO_LOW`: User's guess is less than the secret number.
  - `ALREADY_GUESSED`: Number was already entered in this round (no attempt penalty).
  - `INVALID_RANGE`: Guess is outside 1–100.
  - `GAME_OVER`: Remaining attempts reached 0 without a correct guess.

- **`GuessResult` (Dataclass)**:
  - `status: GuessStatus`
  - `message: str`
  - `attempts_used: int`
  - `attempts_left: int`
  - `elapsed_time: float`

#### Classes
- **`HintManager`**:
  - Generates progressive hints based on the `target_number` and current hint index:
    - *Hint 1 (Parity)*: "The number is EVEN" or "The number is ODD".
    - *Hint 2 (Divisibility)*: Checks divisibility by common factors (10, 5, 3, 7, etc.) or prime status.
    - *Hint 3 (Range Bracket)*: Tightens the range (e.g. "The number is between 25 and 45").
    - *Hint 4+ (Digit Sum / Advanced)*: "The sum of the digits is X".

- **`GameSession`**:
  - `__init__(difficulty: Difficulty, target_number: Optional[int] = None)`: Initializes secret number (random 1-100 if not provided for deterministic testing), attempt counters, guess history list, and starts timer.
  - `guess(number: int) -> GuessResult`: Evaluates the guess, updates state and history, decrements remaining attempts if valid and new, stops timer upon win/loss.
  - `get_hint() -> str`: Calls `HintManager` to provide next progressive clue.
  - `get_elapsed_time() -> float`: Returns elapsed time in seconds.
  - `is_over() -> bool`: Returns `True` if won or out of attempts.

---

### 3.2 `scores.py` (High Score Manager)

- **Storage Format (`.high_scores.json`)**:
```json
{
  "Easy": {
    "fewest_attempts": 3,
    "best_time_seconds": 8.42,
    "date": "2026-08-18 09:30:00"
  },
  "Medium": {
    "fewest_attempts": 4,
    "best_time_seconds": 12.15,
    "date": "2026-08-18 09:35:00"
  },
  "Hard": {
    "fewest_attempts": null,
    "best_time_seconds": null,
    "date": null
  }
}
```

- **`HighScoreManager`**:
  - `load_scores() -> dict`: Reads JSON file; initializes default structure if missing or corrupted.
  - `save_scores() -> None`: Atomic write to JSON file.
  - `record_score(difficulty_name: str, attempts: int, elapsed_time: float) -> Tuple[bool, bool]`: Updates high score if attempts are fewer, or if attempts tie and time is faster. Returns `(is_new_attempts_record, is_new_time_record)`.
  - `get_scores_table() -> str`: Formats a clean ASCII table for CLI display.

---

### 3.3 `main.py` (CLI Presentation & Controller)

- **Menu Options**:
  1. Play Game
  2. View High Scores
  3. Reset High Scores
  4. Rules & Instructions
  5. Exit
- **Interactive In-Game Commands**:
  - Integers `1-100`: Evaluated as guess.
  - `h` or `hint`: Requests a clue.
  - `q` or `quit`: Forfeits the current round.
- **Visual Styling**:
  - Clean ANSI borders, headers, and colored emojis for clear readability.
  - Graceful interrupt handling (`SIGINT` / `Ctrl+C` and `EOFError` / `Ctrl+D`).

---

## 4. Error Handling & Edge Cases

1. **Non-numeric input**: Prompt informs user to enter a valid integer without deducting attempts.
2. **Out of bounds (`< 1` or `> 100`)**: Informs user the range is 1 to 100 without deducting attempts.
3. **Repeated guesses**: Notifies the player that the number was already tried without deducting an extra attempt.
4. **File permission/I/O issues**: High score persistence logs a graceful warning in console if file write fails, without crashing gameplay.
5. **Early exit**: Typing `q` during a round gracefully reveals the secret number and returns to menu.

---

## 5. Verification & Testing Plan

### Automated Unit Tests (`tests/test_game.py` & `tests/test_scores.py`)
- **Game Engine**:
  - Test correct guess on 1st attempt, middle attempt, last attempt.
  - Test too high / too low responses.
  - Test attempts exhaustion (Game Over).
  - Test repeated guesses don't decrement attempts.
  - Test all difficulty attempt limits.
  - Test progressive hint generation.
- **High Scores**:
  - Test fresh initialization when file does not exist.
  - Test new record updates (attempts and time).
  - Test non-records do not overwrite better records.
  - Test corrupted JSON handling.

### Manual Verification
- Execute full game loop in terminal across Easy, Medium, Hard.
- Test hint requests (`h`) and verify hints match secret number.
- Test playing multiple rounds and checking high scores table.
