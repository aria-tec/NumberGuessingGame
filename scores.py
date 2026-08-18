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
                if not isinstance(data, dict):
                    return self._get_default_structure()
                defaults = self._get_default_structure()
                for diff in defaults:
                    if diff not in data or not isinstance(data[diff], dict):
                        data[diff] = defaults[diff]
                return data
        except (json.JSONDecodeError, OSError):
            return self._get_default_structure()

    def save_scores(self, scores: Dict[str, Dict[str, Any]]) -> bool:
        temp_file = f"{self.filepath}.tmp"
        try:
            with open(temp_file, "w", encoding="utf-8") as f:
                json.dump(scores, f, indent=2)
            os.replace(temp_file, self.filepath)
            return True
        except OSError:
            if os.path.exists(temp_file):
                try:
                    os.remove(temp_file)
                except OSError:
                    pass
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
