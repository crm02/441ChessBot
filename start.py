import chess
from human_player import *
from search import *
from ai_player import *

HELP_TEXT = """
Enter moves like e4, Nf3, O-O or e2e4
Commands: moves, board, undo, help, quit
"""

def play_game():
    depth= 5
    board = chess.Board()
    human = choose_color()
    print(HELP_TEXT)

    while not board.is_game_over():
        print(board, "\n")
        if board.turn == human:
            move = get_human_move(board)
            if move is None:
                return
            print(f"You played {board.san(move)}\n")
            board.push(move)
        else:
            move = make_ai_move(board, depth) 
            if move is None:
                print("Make ai move returned None")
                return None
            print(f"AI plays {board.san(move)}\n")
            board.push(move)

    print(board)
    print("Game over:", board.result())


if __name__ == "__main__":
    play_game()
