import chess
from display import display_board

HELP_TEXT = """
Enter moves like e4, Nf3, O-O or e2e4
Commands: moves, board, undo, help, quit
"""


def parse_move(board, text):
    text = text.strip()
    try:
        return board.parse_san(text)
    except ValueError:
        pass
    try:
        move = chess.Move.from_uci(text.lower())
        if move in board.legal_moves:
            return move
    except ValueError:
        pass
    return None


def get_human_move(board: chess.Board, human_color):
    while True:
        side = "White" if board.turn == chess.WHITE else "Black"
        text = input(f"{side} to move: ").strip()
        if not text:
            continue
        cmd = text.lower()

        if cmd in ("quit", "exit", "q"):
            return None
        if cmd == "help":
            print(HELP_TEXT)
            continue
        if cmd == "board":
            print(board, "\n")
            continue
        if cmd == "moves":
            print(", ".join(board.san(m) for m in board.legal_moves), "\n")
            continue
        if cmd == "undo":
            # undo both the AI move and the player move
            if len(board.move_stack) >= 2:
                board.pop()
                board.pop()
                display_board(board, board.turn)
            else:
                print("Nothing to undo.\n")
            continue

        move = parse_move(board, text)
        if move is None:
            print(f"{text} is not a legal move\n")
            continue
        return move


def choose_color():
    while True:
        c = input("Play as white or black? (w/b): ").strip().lower()
        if c in ("w", "white"):
            return chess.WHITE
        if c in ("b", "black"):
            return chess.BLACK


