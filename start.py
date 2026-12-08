import chess
from display import display_board
from human_player import choose_color, get_human_move
from ai_player import make_ai_move
import math

HELP_TEXT = """
Enter moves like e4, Nf3, O-O or e2e4
Commands: moves, board, undo, help, quit
"""

# Difficulty settings: (name, maximum search depth, seconds per move).
DIFFICULTIES = {
    "1": ("Beginner", 1, 0.25),
    "2": ("Easy", 2, 0.5),
    "3": ("Normal", 4, 2.0),
    "4": ("Hard", 20, 5.0),
    "5": ("Expert", 30, 15.0),
}


def choose_difficulty():
    print("\nChoose AI difficulty:")
    for key, (name, depth, seconds) in DIFFICULTIES.items():
        print(f"  {key}. {name:<8} (depth {depth}, {seconds:g}s per move)")
    print("  6. Custom")

    while True:
        choice = input("Difficulty [3]: ").strip() or "3"
        if choice in DIFFICULTIES:
            return DIFFICULTIES[choice]
        if choice == "6":
            while True:
                try:
                    depth = int(input("Maximum search depth (1-64): "))
                    seconds = float(input("Time limit per move (seconds): "))
                    if 1 <= depth <= 64 and math.isfinite(seconds) and seconds > 0:
                        return "Custom", depth, seconds
                except ValueError:
                    pass
                print("Enter a depth from 1 to 64 and a positive, finite time limit.")
        print("Please select a difficulty from 1 to 6.")


def play_game():
    board = chess.Board()
    human = choose_color()
    difficulty, depth, time_limit = choose_difficulty()
    print(f"\nAI: {difficulty} | Max depth: {depth} | Time limit: {time_limit:g}s per move")
    print(HELP_TEXT)

    while not board.is_game_over():
        display_board(board, human)
        if board.turn == human:
            move = get_human_move(board, human)
            if move is None:
                return
            print(f"You played {board.san(move)}\n")
            board.push(move)
        else:
            move = make_ai_move(board, depth, time_limit)
            if move is None:
                print("Make ai move returned None")
                return None
            print(f"AI plays {board.san(move)}\n")
            board.push(move)

    display_board(board, human)
    print("Game over:", board.result())


if __name__ == "__main__":
    play_game()

