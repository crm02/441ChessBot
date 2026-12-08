import chess
import time
import chess.polyglot
from search import evaluate_board

class SearchTimeout(Exception):
    pass
def check_timeout(deadline):
    if time.perf_counter() >= deadline:
        raise SearchTimeout()

# Each entry contains: (depth, score, flag, best_move).
transposition_table = {}
EXACT = "EXACT"
LOWER_BOUND = "LOWER_BOUND"
UPPER_BOUND = "UPPER_BOUND"

MAX_TABLE_ENTRIES = 200_000
MATE_SCORE = 100000
MATE_THRESHOLD = 90000

PIECE_VALUES = {
    chess.PAWN: 1,
    chess.KNIGHT: 3,
    chess.BISHOP: 3,
    chess.ROOK: 5,
    chess.QUEEN: 9,
    chess.KING: 20,
}


def get_board_hash(board: chess.Board):
    return chess.polyglot.zobrist_hash(board)


def get_table_key(board):
    # The halfmove clock matters for the automatic 75-move draw.
    # Repetition history is not part of this key (see note below).
    return get_board_hash(board), board.halfmove_clock


def score_to_table(score, depth):
    # Original mate scores include remaining search depth.
    # Remove that depth so a cached mate score is relative to this position.
    if score >= MATE_THRESHOLD:
        return score - depth
    if score <= -MATE_THRESHOLD:
        return score + depth
    return score


def score_from_table(score, depth):
    if score >= MATE_THRESHOLD:
        return score + depth
    if score <= -MATE_THRESHOLD:
        return score - depth
    return score


def store_entry(key, depth, score, flag, best_move):
    old = transposition_table.get(key)
    if old is not None:
        old_depth, _, old_flag, _ = old
        # Prefer deeper entries, and exact scores at the same depth.
        if old_depth > depth:
            return
        if old_depth == depth and old_flag == EXACT and flag != EXACT:
            return
    elif len(transposition_table) >= MAX_TABLE_ENTRIES:
        return

    transposition_table[key] = (
        depth, score_to_table(score, depth), flag, best_move
    )


def order_moves(board, tt_move=None, *, moves=None):
    def move_score(move):
        # Try the best move from an earlier search first.
        if move == tt_move:
            return 10000

        score = 0
        if board.is_capture(move):
            attacker = board.piece_type_at(move.from_square)
            if board.is_en_passant(move):
                victim = chess.PAWN
            else:
                victim = board.piece_type_at(move.to_square)
            score += 100 + 10 * PIECE_VALUES[victim] - PIECE_VALUES[attacker]

        if move.promotion:
            score += 100 + PIECE_VALUES[move.promotion]

        return score

    if moves is None:
        moves = board.legal_moves
    return sorted(moves, key=move_score, reverse=True)


# Limit ordinary tactical continuations to keep the search manageable.
# Check evasions are never skipped because of this soft limit.
MAX_QUIESCENCE_PLY = 8


def quiescence(board, alpha, beta, maxNode, deadline=float("inf"), qply=0):
    """Search tactical continuations beyond the main depth limit.

    All scores remain White-relative, just like alpha_beta().
    qply is the number of moves beyond the ordinary search horizon.
    """
    check_timeout(deadline)

    outcome = board.outcome()
    if outcome is not None:
        # Preserve the main search's mate-distance convention at depth 0.
        # A mate further beyond the horizon is worth slightly less.
        if outcome.winner == chess.WHITE:
            return MATE_SCORE - qply
        if outcome.winner == chess.BLACK:
            return -MATE_SCORE + qply
        return 0

    if board.is_check():
        # Standing pat is illegal while in check. Search every legal evasion,
        # including quiet king moves and blocking moves, even at the soft cap.
        best = float("-inf") if maxNode else float("inf")
        moves = board.legal_moves
    else:
        # Standing pat: accept the current evaluation without further captures.
        best = evaluate_board(board)
        if maxNode:
            if best >= beta:
                return best
            alpha = max(alpha, best)
        else:
            if best <= alpha:
                return best
            beta = min(beta, best)

        if qply >= MAX_QUIESCENCE_PLY:
            return best

        moves = list(board.generate_legal_captures())

        # Capturing promotions are already included. Add quiet promotions
        # without generating every quiet move in the position.
        promotion_rank = chess.BB_RANK_8 if board.turn == chess.WHITE else chess.BB_RANK_1
        pawns = board.pieces_mask(chess.PAWN, board.turn)
        moves.extend(board.generate_legal_moves(
            from_mask=pawns,
            to_mask=promotion_rank & ~board.occupied,
        ))

    for move in order_moves(board, moves=moves):
        board.push(move)
        try:
            score = quiescence(board, alpha, beta, not maxNode, deadline, qply + 1)
        finally:
            # Restore the board even if a deeper search exceeds the deadline.
            board.pop()

        if maxNode:
            best = max(best, score)
            alpha = max(alpha, best)
        else:
            best = min(best, score)
            beta = min(beta, best)

        if alpha >= beta:
            break

    return best


def alpha_beta(board, depth, alpha, beta, maxNode, deadline = float("inf")):
    """Return the best score using minimax, alpha-beta and a TT."""
    check_timeout(deadline)

    # Quiescence handles both terminal checks and tactical leaf evaluation.
    if depth <= 0:
        return quiescence(board, alpha, beta, maxNode, deadline)

    # Check actual game-ending conditions before accepting cached scores.
    outcome = board.outcome()
    if outcome is not None:
        if outcome.winner == chess.WHITE:
            return MATE_SCORE + depth
        if outcome.winner == chess.BLACK:
            return -MATE_SCORE - depth
        return 0

    alpha_original = alpha
    beta_original = beta

    key = get_table_key(board)
    entry = transposition_table.get(key)
    tt_move = None

    if entry is not None:
        stored_depth, stored_score, flag, tt_move = entry
        if stored_depth >= depth:
            score = score_from_table(stored_score, depth)

            if flag == EXACT:
                return score
            if flag == LOWER_BOUND and score >= beta:
                return score
            if flag == UPPER_BOUND and score <= alpha:
                return score

        # Even when we cannot reuse the score, tt_move helps move ordering.

    best = float("-inf") if maxNode else float("inf")
    best_move = None

    for move in order_moves(board, tt_move):
        board.push(move)
        try:
            score = alpha_beta(board, depth - 1, alpha, beta, not maxNode, deadline)
        finally:
            board.pop()

        if best_move is None or (maxNode and score > best) or (
            not maxNode and score < best
        ):
            best = score
            best_move = move

        if maxNode:
            alpha = max(alpha, best)
        else:
            beta = min(beta, best)

        if beta <= alpha:
            break

    # Classify the result using the original search window.
    if best <= alpha_original:
        flag = UPPER_BOUND
    elif best >= beta_original:
        flag = LOWER_BOUND
    else:
        flag = EXACT

    store_entry(key, depth, best, flag, best_move)
    return best


def find_best_move_alpha_beta(board, depth, *, clear_table=True, deadline = float("inf")):
    """Choose a legal chess.Move for the current player."""
    if depth < 1:
        raise ValueError("Depth must be at least 1.")

    if clear_table:
        transposition_table.clear()

    if board.is_game_over():
        return None

    key = get_table_key(board)
    entry = transposition_table.get(key)
    tt_move = entry[3] if entry is not None else None

    best_move = None
    maxNode = board.turn == chess.WHITE
    alpha = float("-inf")
    beta = float("inf")
    best = alpha if maxNode else beta

    for move in order_moves(board, tt_move):
        check_timeout(deadline)
        board.push(move)
        try:
            score = alpha_beta(board, depth - 1, alpha, beta, not maxNode, deadline)
        finally:
            board.pop()

        if best_move is None or (maxNode and score > best) or (
            not maxNode and score < best
        ):
            best = score
            best_move = move

        if maxNode:
            alpha = max(alpha, best)
        else:
            beta = min(beta, best)

    # The root was searched with a full window.
    store_entry(key, depth, best, EXACT, best_move)
    return best_move



def iterative_deepening(
    board: chess.Board,
    max_depth,
    time_limit=3.0
):
    if max_depth < 1:
        raise ValueError("Depth must be at least 1.")

    if time_limit <= 0:
        raise ValueError("Time limit must be positive.")

    if board.is_game_over():
        return None

    start_time = time.perf_counter()
    deadline = start_time + time_limit

    transposition_table.clear()

    # Fallback in case depth 1 cannot be completed
    best_move = next(iter(board.legal_moves))
    completed_depth = 0

    for depth in range(1, max_depth + 1):
        try:
            move = find_best_move_alpha_beta(
                board,
                depth,
                clear_table=False,
                deadline=deadline
            )

            if move is None:
                break

            best_move = move
            completed_depth = depth

        except SearchTimeout:
            break

    elapsed = time.perf_counter() - start_time

    print(f"AI search time: {elapsed:.3f}s")
    print(f"Completed depth: {completed_depth}")
    print(f"Cached positions: {len(transposition_table):,}")

    return best_move


# Optional alias retained for compatibility.
alphaBeta = alpha_beta

# Note: Like a basic chess-engine TT, this key does not encode the
# full repetition history. Outcome checks still recognize actual terminal
# draws, but cached nonterminal scores may depend on a different path.


