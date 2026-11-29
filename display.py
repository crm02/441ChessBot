import chess

LIGHT = "\033[48;2;233;220;196m"
DARK = "\033[48;2;136;155;118m"
HIGHLIGHT = "\033[48;2;214;200;91m"

FOREGROUND = "\033[38;2;25;25;25m"
RESET = "\033[0m"


def display_board(board, orientation=chess.WHITE):
    ranks = range(7, -1, -1)
    files = range(8)

    if orientation == chess.BLACK:
        ranks = range(8)
        files = range(7, -1, -1)

    last_move = board.peek() if board.move_stack else None

    print()

    for rank in ranks:
        print(f" {rank + 1} ", end="")

        for file in files:
            square = chess.square(file, rank)
            piece = board.piece_at(square)

            # Determine the square color
            color = (
                DARK if (rank + file) % 2 == 0
                else LIGHT
            )

            # Highlight the previous move
            if last_move and square in (
                last_move.from_square,
                last_move.to_square
            ):
                color = HIGHLIGHT

            # Get the chess piece symbol
            symbol = piece.unicode_symbol() if piece else " "

            print(
                f"{color}{FOREGROUND} {symbol} {RESET}",
                end=""
            )

        print()

    print("   ", end="")

    for file in files:
        print(f" {chess.FILE_NAMES[file]} ", end="")

    print("\n")

    side = "White" if board.turn else "Black"
    print(f"{side} to move")

    if board.is_check():
        print("CHECK!")

    print()
