
import sys
import json
import io
import contextlib
import chess

from ai_player import make_ai_move


def suggest_move(board, depth, time_limit):
    with contextlib.redirect_stdout(io.StringIO()) as log:
        move = make_ai_move(board.copy(), depth, time_limit)

    if move is None:
        return {"ok": False, "error": "No move available"}

    return {
        "ok": True,
        "uci": move.uci(),
        "san": board.san(move),
        "search_log": log.getvalue()
    }


def human_move(board, uci):
    try:
        move = chess.Move.from_uci(uci)
    except ValueError:
        return {"ok": False, "error": "Invalid move format"}

    if move not in board.legal_moves:
        return {"ok": False, "error": "Illegal move"}

    san = board.san(move)
    board.push(move)

    return {
        "ok": True,
        "uci": uci,
        "san": san,
        "fen": board.fen(),
        "game_over": board.is_game_over()
    }


def ai_move(board, depth, time_limit):
    with contextlib.redirect_stdout(io.StringIO()) as log:
        move = make_ai_move(board.copy(), depth, time_limit)

    if move is None:
        return {"ok": False, "error": "No move available"}

    san = board.san(move)
    board.push(move)

    return {
        "ok": True,
        "uci": move.uci(),
        "san": san,
        "fen": board.fen(),
        "game_over": board.is_game_over(),
        "search_log": log.getvalue()
    }


if __name__ == "__main__":
    action = sys.argv[1]
    fen = sys.argv[2]
    depth = int(sys.argv[3])
    time_limit = float(sys.argv[4])

    board = chess.Board(fen)

    if action == "suggest":
        result = suggest_move(board, depth, time_limit)

    elif action == "human_move":
        result = human_move(board, sys.argv[5])

    elif action == "ai_move":
        result = ai_move(board, depth, time_limit)

    else:
        result = {"ok": False, "error": "Unknown action"}

    print(json.dumps(result))
