import chess #python-chess library

VALUES = {chess.PAWN: 1, chess.KNIGHT: 3, chess.BISHOP: 3, chess.ROOK: 5, chess.QUEEN: 9, chess.KING: 0}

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
def evaluate_board(board): # heuristc function for material peices only. Doesn't evaluate checkmate, or promotion
    score = 0

    for piece_type, value in VALUES.items():
        white_count = board.pieces_mask(
            piece_type, chess.WHITE
        ).bit_count()

        black_count = board.pieces_mask(
            piece_type, chess.BLACK
        ).bit_count()

        score += value * (white_count - black_count)

    return score
