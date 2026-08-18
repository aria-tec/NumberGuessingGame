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
                    att_word = "attempt" if result.attempts_used == 1 else "attempts"
                    print(f"🏆 NEW HIGH SCORE! Fewest attempts for {difficulty.display_name}: {result.attempts_used} {att_word}!")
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
