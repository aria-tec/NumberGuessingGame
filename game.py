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
            if target == 1:
                return "💡 [Hint 2/4] The number is 1 (neither prime nor composite)."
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


class GameSession:
    def __init__(self, difficulty: Difficulty, target_number: Optional[int] = None):
        self.difficulty = difficulty
        self.target_number = target_number if target_number is not None else random.randint(1, 100)
        self.attempts_used = 0
        self.guess_history: List[int] = []
        self._hint_count = 0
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

    def get_hint(self) -> str:
        hint = HintManager.get_hint(self.target_number, self._hint_count)
        self._hint_count += 1
        return hint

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
            att_word = "attempt" if self.attempts_used == 1 else "attempts"
            return GuessResult(
                status=GuessStatus.CORRECT,
                message=f"Congratulations! You guessed the correct number in {self.attempts_used} {att_word}.",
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

