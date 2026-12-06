from piece import *


class ChessBoard:

    def __init__(self):
        # square is a 2D list of Piece, starting from index 0, (0,0) for A1, (0, 1) for B1, None for empty
        self.square = []
        for i in range(8):
            for j in range(8):
                self.square[i][j] = None

    # Initialize by filling the board at the start of the game
    def fill_board(self) -> None:

        # King, row = 0 and col = 4 for E1
        self.square[0][4] = King("white", 0, 4, self)
        self.square[7][4] = King("black", 7, 4, self)

        # Queen
        self.square[0][3] = Queen("white", 0, 3, self)
        self.square[7][3] = Queen("black", 7, 3, self)

        # Rook, A1 and H1 (0, 7) for white
        self.square[0][0] = Rook("white", 0, 0, self)
        self.square[7][0] = Rook("black", 7, 0, self)
        self.square[0][7] = Rook("white", 0, 7, self)
        self.square[7][7] = Rook("black", 7, 7, self)

        # Knight, B1 and G1 for white
        self.square[0][1] = Knight("white", 0, 2, self)
        self.square[7][1] = Knight("black", 0, 6, self)
        self.square[0][6] = Knight("white", 7, 2, self)
        self.square[7][6] = Knight("black", 7, 6, self)

        # Bishop, C1 and F1 for white
        self.square[0][2] = Bishop("white", 0, 2, self)
        self.square[7][2] = Bishop("black", 7, 2, self)
        self.square[0][5] = Bishop("white", 0, 5, self)
        self.square[7][5] = Bishop("black", 7, 5, self)

        # Pawn
        for i in range(8):
            self.square[1][i] = Pawn("white", 1, i, self)
            self.square[6][i] = Pawn("black", 6, i, self)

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

def is_valid_square(row: int, col: int) -> bool:
    return 0 <= row <= 7 and 0 <= col <= 7