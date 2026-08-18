import unittest
from unittest.mock import patch, MagicMock
import io
import os
import tempfile
import sys

from game import Difficulty, GameSession, GuessStatus
from scores import HighScoreManager
import main


class TestPromptDifficulty(unittest.TestCase):
    @patch('builtins.input', side_effect=['1'])
    def test_prompt_difficulty_easy(self, mock_input):
        with patch('sys.stdout', new=io.StringIO()) as fake_out:
            diff = main.prompt_difficulty()
            self.assertEqual(diff, Difficulty.EASY)
            self.assertIn("Please select the difficulty level:", fake_out.getvalue())

    @patch('builtins.input', side_effect=['2'])
    def test_prompt_difficulty_medium(self, mock_input):
        with patch('sys.stdout', new=io.StringIO()) as fake_out:
            diff = main.prompt_difficulty()
            self.assertEqual(diff, Difficulty.MEDIUM)
            self.assertIn("Please select the difficulty level:", fake_out.getvalue())

    @patch('builtins.input', side_effect=['3'])
    def test_prompt_difficulty_hard(self, mock_input):
        with patch('sys.stdout', new=io.StringIO()) as fake_out:
            diff = main.prompt_difficulty()
            self.assertEqual(diff, Difficulty.HARD)
            self.assertIn("Please select the difficulty level:", fake_out.getvalue())

    @patch('builtins.input', side_effect=['invalid', '99', 'easy'])
    def test_prompt_difficulty_invalid_then_valid(self, mock_input):
        with patch('sys.stdout', new=io.StringIO()) as fake_out:
            diff = main.prompt_difficulty()
            self.assertEqual(diff, Difficulty.EASY)
            output = fake_out.getvalue()
            self.assertIn("Invalid selection", output)

    @patch('builtins.input', side_effect=KeyboardInterrupt)
    def test_prompt_difficulty_keyboard_interrupt(self, mock_input):
        with patch('sys.stdout', new=io.StringIO()) as fake_out:
            with self.assertRaises(SystemExit) as cm:
                main.prompt_difficulty()
            self.assertEqual(cm.exception.code, 0)
            self.assertIn("Exiting...", fake_out.getvalue())

    @patch('builtins.input', side_effect=EOFError)
    def test_prompt_difficulty_eof_error(self, mock_input):
        with patch('sys.stdout', new=io.StringIO()) as fake_out:
            with self.assertRaises(SystemExit) as cm:
                main.prompt_difficulty()
            self.assertEqual(cm.exception.code, 0)
            self.assertIn("Exiting...", fake_out.getvalue())


class TestPlayRound(unittest.TestCase):
    def setUp(self):
        self.temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".json")
        self.temp_file.close()
        self.score_manager = HighScoreManager(filepath=self.temp_file.name)

    def tearDown(self):
        if os.path.exists(self.temp_file.name):
            os.remove(self.temp_file.name)

    @patch('main.prompt_difficulty', return_value=Difficulty.EASY)
    @patch('game.random.randint', return_value=42)
    @patch('builtins.input', side_effect=['42'])
    def test_play_round_win_first_try(self, mock_input, mock_rand, mock_diff):
        with patch('sys.stdout', new=io.StringIO()) as fake_out:
            main.play_round(self.score_manager)
            output = fake_out.getvalue()
            self.assertIn("Congratulations!", output)
            self.assertIn("Time taken:", output)
            self.assertIn("NEW HIGH SCORE!", output)

    @patch('main.prompt_difficulty', return_value=Difficulty.EASY)
    @patch('game.random.randint', return_value=50)
    @patch('builtins.input', side_effect=['30', '70', '50'])
    def test_play_round_multiple_guesses_win(self, mock_input, mock_rand, mock_diff):
        with patch('sys.stdout', new=io.StringIO()) as fake_out:
            main.play_round(self.score_manager)
            output = fake_out.getvalue()
            self.assertIn("greater than 30", output)
            self.assertIn("less than 70", output)
            self.assertIn("Remaining chances: 9", output)
            self.assertIn("Remaining chances: 8", output)
            self.assertIn("Congratulations!", output)

    @patch('main.prompt_difficulty', return_value=Difficulty.HARD)
    @patch('game.random.randint', return_value=50)
    @patch('builtins.input', side_effect=['10', '20', '30'])
    def test_play_round_loss(self, mock_input, mock_rand, mock_diff):
        with patch('sys.stdout', new=io.StringIO()) as fake_out:
            main.play_round(self.score_manager)
            output = fake_out.getvalue()
            self.assertIn("Game Over! You ran out of chances. The secret number was 50.", output)

    @patch('main.prompt_difficulty', return_value=Difficulty.EASY)
    @patch('game.random.randint', return_value=50)
    @patch('builtins.input', side_effect=['q'])
    def test_play_round_forfeit_q(self, mock_input, mock_rand, mock_diff):
        with patch('sys.stdout', new=io.StringIO()) as fake_out:
            main.play_round(self.score_manager)
            output = fake_out.getvalue()
            self.assertIn("You forfeited the round! The secret number was 50.", output)

    @patch('main.prompt_difficulty', return_value=Difficulty.EASY)
    @patch('game.random.randint', return_value=50)
    @patch('builtins.input', side_effect=['quit'])
    def test_play_round_forfeit_quit(self, mock_input, mock_rand, mock_diff):
        with patch('sys.stdout', new=io.StringIO()) as fake_out:
            main.play_round(self.score_manager)
            output = fake_out.getvalue()
            self.assertIn("You forfeited the round! The secret number was 50.", output)

    @patch('main.prompt_difficulty', return_value=Difficulty.EASY)
    @patch('game.random.randint', return_value=42)
    @patch('builtins.input', side_effect=['', '   ', 'h', 'hint', '42'])
    def test_play_round_empty_input_and_hints(self, mock_input, mock_rand, mock_diff):
        with patch('sys.stdout', new=io.StringIO()) as fake_out:
            main.play_round(self.score_manager)
            output = fake_out.getvalue()
            self.assertIn("Hint 1/4", output)
            self.assertIn("Hint 2/4", output)
            self.assertIn("Congratulations!", output)

    @patch('main.prompt_difficulty', return_value=Difficulty.EASY)
    @patch('game.random.randint', return_value=42)
    @patch('builtins.input', side_effect=['invalid_string', '42'])
    def test_play_round_invalid_value(self, mock_input, mock_rand, mock_diff):
        with patch('sys.stdout', new=io.StringIO()) as fake_out:
            main.play_round(self.score_manager)
            output = fake_out.getvalue()
            self.assertIn("Invalid input! Please enter a whole number", output)
            self.assertIn("Congratulations!", output)

    @patch('main.prompt_difficulty', return_value=Difficulty.EASY)
    @patch('game.random.randint', return_value=42)
    @patch('builtins.input', side_effect=KeyboardInterrupt)
    def test_play_round_keyboard_interrupt(self, mock_input, mock_rand, mock_diff):
        with patch('sys.stdout', new=io.StringIO()) as fake_out:
            main.play_round(self.score_manager)
            output = fake_out.getvalue()
            self.assertIn("Round interrupted. The secret number was 42.", output)

    @patch('main.prompt_difficulty', return_value=Difficulty.EASY)
    @patch('game.random.randint', return_value=42)
    @patch('builtins.input', side_effect=EOFError)
    def test_play_round_eof_error(self, mock_input, mock_rand, mock_diff):
        with patch('sys.stdout', new=io.StringIO()) as fake_out:
            main.play_round(self.score_manager)
            output = fake_out.getvalue()
            self.assertIn("Round interrupted. The secret number was 42.", output)

    @patch('main.prompt_difficulty', return_value=Difficulty.EASY)
    @patch('game.random.randint', return_value=42)
    @patch('builtins.input', side_effect=['42'])
    def test_play_round_speed_record_message(self, mock_input, mock_rand, mock_diff):
        # Mock score_manager to return (False, True) -> speed record
        self.score_manager.record_score = MagicMock(return_value=(False, True))
        with patch('sys.stdout', new=io.StringIO()) as fake_out:
            main.play_round(self.score_manager)
            output = fake_out.getvalue()
            self.assertIn("NEW SPEED RECORD", output)


class TestShowRules(unittest.TestCase):
    def test_show_rules_output(self):
        with patch('sys.stdout', new=io.StringIO()) as fake_out:
            main.show_rules()
            output = fake_out.getvalue()
            self.assertIn("HOW TO PLAY", output)
            self.assertIn("Easy: 10 attempts", output)
            self.assertIn("Medium: 5 attempts", output)
            self.assertIn("Hard: 3 attempts", output)


class TestMainIntegration(unittest.TestCase):
    @patch('main.HighScoreManager')
    @patch('builtins.input', side_effect=['5'])
    def test_main_exit_option_5(self, mock_input, mock_mgr_cls):
        with patch('sys.stdout', new=io.StringIO()) as fake_out:
            main.main()
            output = fake_out.getvalue()
            self.assertIn("WELCOME TO THE NUMBER GUESSING GAME", output)
            self.assertIn("Thanks for playing Number Guessing Game! Goodbye!", output)

    @patch('main.HighScoreManager')
    @patch('builtins.input', side_effect=['quit'])
    def test_main_exit_option_quit(self, mock_input, mock_mgr_cls):
        with patch('sys.stdout', new=io.StringIO()) as fake_out:
            main.main()
            output = fake_out.getvalue()
            self.assertIn("Thanks for playing Number Guessing Game! Goodbye!", output)

    @patch('main.HighScoreManager')
    @patch('builtins.input', side_effect=['4', '5'])
    def test_main_view_rules(self, mock_input, mock_mgr_cls):
        with patch('sys.stdout', new=io.StringIO()) as fake_out:
            main.main()
            output = fake_out.getvalue()
            self.assertIn("HOW TO PLAY", output)

    @patch('main.HighScoreManager')
    @patch('builtins.input', side_effect=['2', '5'])
    def test_main_view_high_scores(self, mock_input, mock_mgr_cls):
        mock_mgr = MagicMock()
        mock_mgr.get_scores_table.return_value = "MOCK_SCORES_TABLE"
        mock_mgr_cls.return_value = mock_mgr

        with patch('sys.stdout', new=io.StringIO()) as fake_out:
            main.main()
            output = fake_out.getvalue()
            self.assertIn("MOCK_SCORES_TABLE", output)

    @patch('main.HighScoreManager')
    @patch('builtins.input', side_effect=['3', 'y', '5'])
    def test_main_reset_high_scores_confirmed(self, mock_input, mock_mgr_cls):
        mock_mgr = MagicMock()
        mock_mgr_cls.return_value = mock_mgr

        with patch('sys.stdout', new=io.StringIO()) as fake_out:
            main.main()
            mock_mgr.reset_scores.assert_called_once()
            self.assertIn("High scores have been reset.", fake_out.getvalue())

    @patch('main.HighScoreManager')
    @patch('builtins.input', side_effect=['3', 'n', '5'])
    def test_main_reset_high_scores_cancelled(self, mock_input, mock_mgr_cls):
        mock_mgr = MagicMock()
        mock_mgr_cls.return_value = mock_mgr

        with patch('sys.stdout', new=io.StringIO()):
            main.main()
            mock_mgr.reset_scores.assert_not_called()

    @patch('main.play_round')
    @patch('main.HighScoreManager')
    @patch('builtins.input', side_effect=['1', 'n', '5'])
    def test_main_play_game_single_round(self, mock_input, mock_mgr_cls, mock_play):
        with patch('sys.stdout', new=io.StringIO()):
            main.main()
            mock_play.assert_called_once()

    @patch('main.play_round')
    @patch('main.HighScoreManager')
    @patch('builtins.input', side_effect=['1', 'y', 'n', '5'])
    def test_main_play_game_replay_loop(self, mock_input, mock_mgr_cls, mock_play):
        with patch('sys.stdout', new=io.StringIO()):
            main.main()
            self.assertEqual(mock_play.call_count, 2)

    @patch('main.play_round')
    @patch('main.HighScoreManager')
    @patch('builtins.input', side_effect=['1', KeyboardInterrupt, '5'])
    def test_main_play_game_replay_prompt_interrupt(self, mock_input, mock_mgr_cls, mock_play):
        with patch('sys.stdout', new=io.StringIO()):
            main.main()
            self.assertEqual(mock_play.call_count, 1)

    @patch('main.HighScoreManager')
    @patch('builtins.input', side_effect=['99', 'invalid', '5'])
    def test_main_invalid_menu_choices(self, mock_input, mock_mgr_cls):
        with patch('sys.stdout', new=io.StringIO()) as fake_out:
            main.main()
            output = fake_out.getvalue()
            self.assertIn("Invalid choice. Please choose 1, 2, 3, 4, or 5.", output)

    @patch('main.HighScoreManager')
    @patch('builtins.input', side_effect=KeyboardInterrupt)
    def test_main_keyboard_interrupt(self, mock_input, mock_mgr_cls):
        with patch('sys.stdout', new=io.StringIO()) as fake_out:
            main.main()
            self.assertIn("Thanks for playing Number Guessing Game! Goodbye!", fake_out.getvalue())

    @patch('main.HighScoreManager')
    @patch('builtins.input', side_effect=EOFError)
    def test_main_eof_error(self, mock_input, mock_mgr_cls):
        with patch('sys.stdout', new=io.StringIO()) as fake_out:
            main.main()
            self.assertIn("Thanks for playing Number Guessing Game! Goodbye!", fake_out.getvalue())

    @patch('game.random.randint', return_value=77)
    def test_full_game_e2e_play_through(self, mock_randint):
        # Full end-to-end integration without mocking HighScoreManager or play_round
        with tempfile.NamedTemporaryFile(delete=False, suffix=".json") as temp_file:
            temp_path = temp_file.name

        try:
            with patch('scores.DEFAULT_SCORES_FILE', temp_path):
                # 1: Play Game -> 1 (Easy) -> 77 (win) -> n (no replay) -> 2 (View High Scores) -> 5 (Exit)
                inputs = ['1', '1', '77', 'n', '2', '5']
                with patch('builtins.input', side_effect=inputs):
                    with patch('sys.stdout', new=io.StringIO()) as fake_out:
                        main.main()
                        output = fake_out.getvalue()
                        self.assertIn("WELCOME TO THE NUMBER GUESSING GAME", output)
                        self.assertIn("Great! You have selected the Easy difficulty level (10 chances).", output)
                        self.assertIn("Congratulations! You guessed the correct number in 1 attempts.", output)
                        self.assertIn("HIGH SCORES LEADERBOARD", output)
                        self.assertIn("Easy         | 1", output)
                        self.assertIn("Thanks for playing Number Guessing Game! Goodbye!", output)
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)


if __name__ == '__main__':
    unittest.main()
