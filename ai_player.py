import chess
from search import find_best_move
from alpha_beta import *

def make_ai_move(board: chess.Board, depth: int):
    """
    finds and returns the AI's best move
    """
    if board.is_game_over():
        return None
    best_move = find_best_move_alpha_beta(board.copy(), depth)
    if best_move is None or best_move not in board.legal_moves:
        raise ValueError("Search returned an invalid move")
    return best_move
