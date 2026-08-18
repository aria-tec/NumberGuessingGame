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

    def test_reset_scores(self):
        self.manager.record_score("Easy", attempts=2, elapsed_time=6.45)
        self.manager.reset_scores()
        scores = self.manager.load_scores()
        self.assertIsNone(scores["Easy"]["fewest_attempts"])
        self.assertIsNone(scores["Easy"]["best_time_seconds"])

    def test_corrupted_json_recovery(self):
        with open(self.filepath, "w", encoding="utf-8") as f:
            f.write("{corrupted json")
        scores = self.manager.load_scores()
        self.assertIn("Easy", scores)
        self.assertIsNone(scores["Easy"]["fewest_attempts"])

    def test_non_dict_json_recovery(self):
        # When JSON is valid JSON but not a dictionary (e.g. a list or integer)
        with open(self.filepath, "w", encoding="utf-8") as f:
            json.dump(["not", "a", "dict"], f)
        scores = self.manager.load_scores()
        self.assertIn("Easy", scores)
        self.assertIsNone(scores["Easy"]["fewest_attempts"])

    def test_malformed_entries_recovery(self):
        # When JSON is a dict but an entry is invalid (e.g., string instead of dict)
        with open(self.filepath, "w", encoding="utf-8") as f:
            json.dump({"Easy": "invalid_structure", "Medium": None}, f)
        scores = self.manager.load_scores()
        self.assertIn("Easy", scores)
        self.assertIsInstance(scores["Easy"], dict)
        self.assertIsNone(scores["Easy"]["fewest_attempts"])
        self.assertIn("Medium", scores)
        self.assertIsInstance(scores["Medium"], dict)


if __name__ == "__main__":
    unittest.main()
