import chess
from alpha_beta import iterative_deepening

def make_ai_move(
    board: chess.Board,
    depth: int,
    time_limit: float = 3.0
):
    if board.is_game_over():
        return None

    best_move = iterative_deepening(
        board.copy(),
        depth,
        time_limit
    )
    if best_move is None or best_move not in board.legal_moves:
        raise ValueError("Search returned an invalid move")

    return best_move

