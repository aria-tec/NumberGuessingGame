import unittest
import time
from game import Difficulty, GuessStatus, GuessResult, GameSession

class TestGameModelsAndInit(unittest.TestCase):
    def test_difficulty_properties(self):
        self.assertEqual(Difficulty.EASY.attempts, 10)
        self.assertEqual(Difficulty.EASY.display_name, "Easy")
        self.assertEqual(Difficulty.MEDIUM.attempts, 5)
        self.assertEqual(Difficulty.MEDIUM.display_name, "Medium")
        self.assertEqual(Difficulty.HARD.attempts, 3)
        self.assertEqual(Difficulty.HARD.display_name, "Hard")

    def test_difficulty_from_choice(self):
        self.assertEqual(Difficulty.from_choice("1"), Difficulty.EASY)
        self.assertEqual(Difficulty.from_choice("easy"), Difficulty.EASY)
        self.assertEqual(Difficulty.from_choice("EASY"), Difficulty.EASY)
        self.assertEqual(Difficulty.from_choice("  easy  "), Difficulty.EASY)
        self.assertEqual(Difficulty.from_choice("2"), Difficulty.MEDIUM)
        self.assertEqual(Difficulty.from_choice("medium"), Difficulty.MEDIUM)
        self.assertEqual(Difficulty.from_choice("3"), Difficulty.HARD)
        self.assertEqual(Difficulty.from_choice("hard"), Difficulty.HARD)
        self.assertIsNone(Difficulty.from_choice("invalid"))
        self.assertIsNone(Difficulty.from_choice(""))

    def test_guess_status_enum(self):
        self.assertEqual(GuessStatus.CORRECT.value, "correct")
        self.assertEqual(GuessStatus.TOO_HIGH.value, "too_high")
        self.assertEqual(GuessStatus.TOO_LOW.value, "too_low")
        self.assertEqual(GuessStatus.ALREADY_GUESSED.value, "already_guessed")
        self.assertEqual(GuessStatus.INVALID_RANGE.value, "invalid_range")
        self.assertEqual(GuessStatus.GAME_OVER.value, "game_over")

    def test_guess_result_dataclass(self):
        result = GuessResult(
            status=GuessStatus.CORRECT,
            message="Congratulations! You guessed the correct number in 3 attempts.",
            attempts_used=3,
            attempts_left=2,
            elapsed_time=12.34
        )
        self.assertEqual(result.status, GuessStatus.CORRECT)
        self.assertEqual(result.message, "Congratulations! You guessed the correct number in 3 attempts.")
        self.assertEqual(result.attempts_used, 3)
        self.assertEqual(result.attempts_left, 2)
        self.assertEqual(result.elapsed_time, 12.34)

    def test_gamesession_initialization(self):
        session = GameSession(Difficulty.MEDIUM, target_number=42)
        self.assertEqual(session.target_number, 42)
        self.assertEqual(session.difficulty, Difficulty.MEDIUM)
        self.assertEqual(session.attempts_used, 0)
        self.assertEqual(session.attempts_left, 5)
        self.assertEqual(session.guess_history, [])
        self.assertFalse(session.is_over())
        self.assertFalse(session.is_won())

    def test_gamesession_default_target_number(self):
        session = GameSession(Difficulty.EASY)
        self.assertGreaterEqual(session.target_number, 1)
        self.assertLessEqual(session.target_number, 100)

    def test_gamesession_elapsed_time(self):
        session = GameSession(Difficulty.HARD, target_number=10)
        session._start_time = 100.0
        session._end_time = 105.456
        self.assertEqual(session.get_elapsed_time(), 5.46)

        # Running session (end_time is None)
        session._end_time = None
        elapsed = session.get_elapsed_time()
        self.assertIsInstance(elapsed, float)
        self.assertGreater(elapsed, 0)


class TestGameSessionGuess(unittest.TestCase):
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

        res_low = session.guess(0)
        self.assertEqual(res_low.status, GuessStatus.INVALID_RANGE)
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
        session = GameSession(Difficulty.HARD, target_number=50)  # 3 attempts
        session.guess(10)
        session.guess(20)
        res3 = session.guess(30)
        self.assertEqual(res3.status, GuessStatus.GAME_OVER)
        self.assertFalse(session.is_won())
        self.assertTrue(session.is_over())
        self.assertEqual(session.attempts_left, 0)

    def test_guess_after_game_over(self):
        session = GameSession(Difficulty.HARD, target_number=50)
        session.guess(10)
        session.guess(20)
        session.guess(30)
        self.assertTrue(session.is_over())
        res = session.guess(40)
        self.assertEqual(res.status, GuessStatus.GAME_OVER)
        self.assertIn("already over", res.message)


if __name__ == "__main__":
    unittest.main()

