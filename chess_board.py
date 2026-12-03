from piece import *


class ChessBoard:

    def __init__(self):
        # board is a 2D list of Piece, starting from index 0, (0,0) for A1, (0, 1) for B1, None for empty
        self.square = [[None for _ in range(8)] for _ in range(8)]

    # Whether a cell is empty
    def is_occupied(self, row: int, col: int) -> bool:
        return self.square[row][col] is not None

    def get_piece(self, row: int, col: int) -> Piece | None:
        # Get a piece object if it is occupied, otherwise return None
        return self.square[row][col]

    def set_piece(self, row, col, value) -> None:
        self.square[row][col] = value

    def get_pieces(self, color: int) -> list[Piece]:
        # Get all the pieces on the board of a given color
        pieces = []
        for i in range(8):
            for j in range(8):
                piece = self.square[i][j]
                if piece is not None and piece.color == color:
                    pieces.append(piece)
            return pieces

        return pieces

    def get_king(self, color):
        for piece in self.get_pieces(color):
            if isinstance(piece, King):
                return piece
        raise ValueError("King does not exist!")