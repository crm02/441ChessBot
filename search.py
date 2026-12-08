import chess #python-chess library

# All evaluation scores are in centipawns, from White's perspective.
VALUES = {
    chess.PAWN: 100,
    chess.KNIGHT: 320,
    chess.BISHOP: 330,
    chess.ROOK: 500,
    chess.QUEEN: 900,
    chess.KING: 0,
}

# Each table is indexed by python-chess square number: a1, b1, ..., h8.
# These are hand-tuned starting values, not experimentally optimized values.
# Black uses the same tables reflected vertically.
PIECE_SQUARE_TABLES = {
    chess.PAWN: (
         0,  0,  0,  0,  0,  0,  0,  0,
         5, 10, 10,-20,-20, 10, 10,  5,
         5, -5,-10,  0,  0,-10, -5,  5,
         0,  0,  0, 20, 20,  0,  0,  0,
         5,  5, 10, 25, 25, 10,  5,  5,
        10, 10, 20, 30, 30, 20, 10, 10,
        50, 50, 50, 50, 50, 50, 50, 50,
         0,  0,  0,  0,  0,  0,  0,  0,
    ),
    chess.KNIGHT: (
        -50,-40,-30,-30,-30,-30,-40,-50,
        -40,-20,  0,  5,  5,  0,-20,-40,
        -30,  5, 10, 15, 15, 10,  5,-30,
        -30,  0, 15, 20, 20, 15,  0,-30,
        -30,  5, 15, 25, 25, 15,  5,-30,
        -30,  0, 10, 15, 15, 10,  0,-30,
        -40,-20,  0,  0,  0,  0,-20,-40,
        -50,-40,-30,-30,-30,-30,-40,-50,
    ),
    chess.BISHOP: (
        -20,-10,-10,-10,-10,-10,-10,-20,
        -10,  5,  0,  0,  0,  0,  5,-10,
        -10, 10, 10, 10, 10, 10, 10,-10,
        -10,  0, 10, 15, 15, 10,  0,-10,
        -10,  5,  5, 15, 15,  5,  5,-10,
        -10,  0,  5, 10, 10,  5,  0,-10,
        -10,  0,  0,  0,  0,  0,  0,-10,
        -20,-10,-10,-10,-10,-10,-10,-20,
    ),
    chess.ROOK: (
          0,  0,  0,  5,  5,  0,  0,  0,
         -5,  0,  0,  0,  0,  0,  0, -5,
         -5,  0,  0,  0,  0,  0,  0, -5,
         -5,  0,  0,  0,  0,  0,  0, -5,
         -5,  0,  0,  0,  0,  0,  0, -5,
         -5,  0,  0,  0,  0,  0,  0, -5,
          5, 10, 10, 10, 10, 10, 10,  5,
          0,  0,  0,  0,  0,  0,  0,  0,
    ),
    chess.QUEEN: (
        -20,-10,-10,  0,  0,-10,-10,-20,
        -10,  0,  5,  0,  0,  5,  0,-10,
        -10,  5,  5,  5,  5,  5,  5,-10,
          0,  0,  5,  5,  5,  5,  0,  0,
          0,  0,  5,  5,  5,  5,  0,  0,
        -10,  0,  5,  5,  5,  5,  0,-10,
        -10,  0,  0,  0,  0,  0,  0,-10,
        -20,-10,-10,  0,  0,-10,-10,-20,
    ),
    # Opening/middlegame: prefer a sheltered or castled king.
    chess.KING: (
         20, 30, 25,-10,  0,-10, 30, 20,
         10, 10,  0,-20,-20,  0, 10, 10,
        -10,-20,-20,-30,-30,-20,-20,-10,
        -20,-30,-30,-40,-40,-30,-30,-20,
        -30,-40,-40,-50,-50,-40,-40,-30,
        -30,-40,-40,-50,-50,-40,-40,-30,
        -30,-40,-40,-50,-50,-40,-40,-30,
        -30,-40,-40,-50,-50,-40,-40,-30,
    ),
}

# Endgame: an active king is useful when heavy pieces are off the board.
KING_ENDGAME_TABLE = (
    -50,-30,-20,-20,-20,-20,-30,-50,
    -30,-10,  0,  0,  0,  0,-10,-30,
    -20,  0, 20, 25, 25, 20,  0,-20,
    -20,  0, 25, 40, 40, 25,  0,-20,
    -20,  0, 25, 40, 40, 25,  0,-20,
    -20,  0, 20, 25, 25, 20,  0,-20,
    -30,-10,  0,  0,  0,  0,-10,-30,
    -50,-30,-20,-20,-20,-20,-30,-50,
)

# Phase is 24 in the starting position and approaches 0 in pawn endgames.
PHASE_WEIGHTS = {
    chess.PAWN: 0, chess.KNIGHT: 1, chess.BISHOP: 1,
    chess.ROOK: 2, chess.QUEEN: 4, chess.KING: 0,
}
MAX_PHASE = 24

# Combine material and positional scores once, rather than at every node.
WHITE_TABLES = {
    piece: tuple(VALUES[piece] + bonus for bonus in table)
    for piece, table in PIECE_SQUARE_TABLES.items()
}
BLACK_TABLES = {
    piece: tuple(table[chess.square_mirror(sq)] for sq in chess.SQUARES)
    for piece, table in WHITE_TABLES.items()
}


# uses alpha and beta for score keeping, but that only applies to Alpha-beta pruning, can change later
# This function recursively tests each legal move that can be made, until depth == 0, or game is over
# it returns a score for the move
def minMax(board, depth, maxNode):
    outcome = board.outcome()

    if outcome is not None:
        if outcome.winner == chess.WHITE:
            return 100000 + depth
        if outcome.winner == chess.BLACK:
            return -100000 - depth
        return 0

    if depth <= 0:
        return evaluate_board(board)

    if maxNode:
        best_score = float("-inf")

        for move in board.legal_moves:
            board.push(move)
            score = minMax(board, depth - 1, False)
            board.pop()

            best_score = max(best_score, score)

        return best_score

    else:
        best_score = float("inf")

        for move in board.legal_moves:
            board.push(move)
            score = minMax(board, depth - 1, True)
            board.pop()

            best_score = min(best_score, score)

        return best_score

# takes move scores from minMax, returns the score that the current node prefers
def find_best_move(board, depth):
    best_move = None

    maxNode = board.turn == chess.WHITE 

    if maxNode:
        alpha = float("-inf")
    else:
        beta = float("inf")

    for i in board.legal_moves:
        board.push(i)

        score = minMax(board, depth-1, not maxNode)

        board.pop()

        if maxNode:
            if score > alpha:
                alpha = score
                best_move = i
        else:
            if score < beta:
                beta = score
                best_move = i
    return best_move
def evaluate_board(board: chess.Board):
    """Material + piece placement, in centipawns from White's perspective."""
    score = 0
    phase = 0

    for piece_type in VALUES:
        if piece_type == chess.KING:
            continue  # The king uses its own phase-dependent table below.

        white = board.pieces_mask(piece_type, chess.WHITE)
        black = board.pieces_mask(piece_type, chess.BLACK)
        white_table = WHITE_TABLES[piece_type]
        black_table = BLACK_TABLES[piece_type]

        for square in chess.scan_forward(white):
            score += white_table[square]
        for square in chess.scan_forward(black):
            score -= black_table[square]

        phase += PHASE_WEIGHTS[piece_type] * (white | black).bit_count()

    phase = min(phase, MAX_PHASE)  # Promotions can increase total phase.
    white_king = board.king(chess.WHITE)
    black_king = board.king(chess.BLACK)
    if white_king is not None and black_king is not None:
        black_king = chess.square_mirror(black_king)
        middle = PIECE_SQUARE_TABLES[chess.KING]
        mg = middle[white_king] - middle[black_king]
        eg = KING_ENDGAME_TABLE[white_king] - KING_ENDGAME_TABLE[black_king]
        numerator = mg * phase + eg * (MAX_PHASE - phase)
        # Round symmetrically so mirrored positions have opposite scores.
        king_score = (abs(numerator) + MAX_PHASE // 2) // MAX_PHASE
        score += king_score if numerator >= 0 else -king_score

    return score

