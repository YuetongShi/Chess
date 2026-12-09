import storage

WHITE = "white"
BLACK = "black"

class Piece:
    def __init__(self, color: str, row: int, col: int, board):
        # color indicates the color black or white, row and column indicate the position
        if color != "white" and color != "black":
            raise ValueError("Piece: invalid color!")
        elif row < 0 or row >= 8:
            raise ValueError("Piece: invalid row!")
        elif col < 0 or col >= 8:
            raise ValueError("Piece: invalid column!")
        elif board is None:
            raise ValueError("Piece: board not set!")

        self.color = color
        self.row = row
        self.col = col
        self.board = board  # The chessboard carrying the piece

    def can_move(self, dest_row, dest_col):
        raise NotImplementedError("Override in subclass")

    def remove_piece(self):
        self.board.set_piece(self.row, self.col, None)
        self.row = -1
        self.col = -1
        return self

    def get_color(self):
        return self.color

# King piece, extends Piece
class King(Piece):
    def __init__(self, color: str, row: int, col: int, board):
        super().__init__(color, row, col, board)

    def __str__(self):
        return "King"

    def can_move(self, dest_row, dest_col):
        # Can not move to the same location
        if self.row == dest_row and self.col == dest_col:
            return False
        if abs(self.row - dest_row) <= 1 and abs(self.col - dest_col) <= 1:
            return True

        castling = (
            ("white",0, 4, 0, 6),  # G1
            ("white",0, 4, 0, 2),  # C1
            ("black",7, 4, 7, 6),  # G8
            ("black",7, 4, 7, 2),  # C8
        )
        return (self.color, self.row, self.col,dest_row, dest_col) in castling

# Queen piece, extends Piece
class Queen(Piece):
    def __init__(self, color: str, row: int, col: int, board):
        super().__init__(color, row, col, board)

    def __str__(self):
        return "Queen"

    def can_move(self, dest_row, dest_col):
        if self.row == dest_row and self.col == dest_col:
            return False

        if abs(self.row - dest_row) == abs(self.col - dest_col):
            return True

        return self.row == dest_row or self.col == dest_col

# Bishop piece, extends Piece
class Bishop(Piece):
    def __init__(self, color: str, row: int, col: int, board):
        super().__init__(color, row, col, board)

    def __str__(self):
        return "Bishop"

    def can_move(self, dest_row, dest_col):
        if self.row == dest_row and self.col == dest_col:
            return False

        return abs(self.row - dest_row) == abs(self.col - dest_col)

class Rook(Piece):
    def __init__(self, color: str, row: int, col: int, board):
        super().__init__(color, row, col, board)

    def __str__(self):
        return "Rook"

    def can_move(self, dest_row, dest_col):
        if self.row == dest_row and self.col == dest_col:
            return False

        return self.row == dest_row or self.col == dest_col

class Knight(Piece):
    def __init__(self, color: str, row: int, col: int, board):
        super().__init__(color, row, col, board)

    def __str__(self):
        return "Knight"

    def can_move(self, dest_row, dest_col):
        if abs(self.row - dest_row) == 1 and abs(self.col - dest_col) == 2:
            return True

        return abs(self.row - dest_row) == 2 and abs(self.col - dest_col) == 1

class Pawn(Piece):
    def __init__(self, color: str, row: int, col: int, board):
        super().__init__(color, row, col, board)

    def __str__(self):
        return "Pawn"

    def can_move(self, dest_row, dest_col):
        # A target available to attack on the same board
        target = self.board.get_piece(dest_row, dest_col)

        # White pawn go from 2 to 8, two-step move allowed at 2
        if self.color == WHITE:
            if self.row == dest_row - 1 and self.col == dest_col and target is None:
                return True
            elif self.row == 1 and self.row == dest_row - 2 and self.col == dest_col and target is None:
                return True

            # Special case for captures
            return self.row == dest_row - 1 and abs(self.col - dest_col) == 1 and target is not None

        # Black pawn go from 7 to 1, two-step move allowed at 7
        elif self.color == BLACK:
            if self.row == dest_row + 1 and self.col == dest_col and target is None:
                return True
            elif self.row == 6 and self.row == dest_row + 2 and self.col == dest_col and target is None:
                return True

            # Special case for captures
            return self.row == dest_row + 1 and abs(self.col - dest_col) == 1 and target is not None

        else:
            raise ValueError("Piece: did not assign color!")

    def promotion(self, new_piece_type):
        if (self.row == 7 and self.color == "white") or (self.row == 0 and self.color == "black"):
            # record position
            row = self.row
            col = self.col
            if new_piece_type == "King":
                raise ValueError("Piece: King cannot be the result of promotion!")
            elif new_piece_type == "Queen":
                new_piece = Queen(self.color, row, col, self.board)
            elif new_piece_type == "Bishop":
                new_piece = Bishop(self.color, row, col, self.board)
            elif new_piece_type == "Rook":
                new_piece = Rook(self.color, row, col, self.board)
            elif new_piece_type == "Knight":
                new_piece = Knight(self.color, row, col, self.board)
            else:
                raise ValueError("Piece: invalid piece!")

            # Remove pawn first
            storage.remove_existing_piece(storage.to_grid_data(self.row, self.col))
            # Add promoted piece after that
            self.board.set_piece(row, col, new_piece)
            info = [new_piece_type, self.color, storage.to_grid_data(self.row, self.col)]
            storage.insert_new_piece(info)