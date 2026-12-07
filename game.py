from chessboard import *
from piece import *
import storage

class Game:
    def __init__(self):
        self.chessboard = ChessBoard()
        self.turn = "white"
        self.chessboard.fill_board()
        self.checkmate = False
        self.tie = False
        self.last_six_rounds = []   # To judge whether it ties due to repetition
        self.movements = 0  # number of moves that have successfully finished

    def is_visible(self, row: int, col: int, dest_row: int, dest_col: int, piece: Piece) -> bool:
        # No need to consider knight
        if isinstance(piece, Knight):
            return True

        # to see horizontal, vertical or diagonal
        row_change = dest_row - row
        col_change = dest_col - col
        # One if there is a change, 0 if not, to determine horizontal, vertical or diagonal, ignore direction
        step_row = (row_change // abs(row_change)) if row_change != 0 else 0
        step_col = (col_change // abs(col_change)) if col_change != 0 else 0

        current_row = row + step_row
        current_col = col + step_col

        while current_row != dest_row or current_col != dest_col:
            if self.chessboard.get_piece(current_row, current_col) is not None:
                return False

            current_row += step_row
            current_col += step_col

        return True

    def is_in_check(self, color):
        king = self.chessboard.get_king(color)
        opponent_color = "black" if color == "white" else "white"
        opponents = self.chessboard.get_pieces(opponent_color)

        for opp in opponents:
            if opp.can_move(king.letter, king.num) and self.is_visible(opp.letter, opp.num, king.letter, king.num, opp):
                return True
        return False

    def is_castling(self, row, col, dest_row, dest_col):
        # only to judge is it a castling move, does not consider valid or not
        piece = self.chessboard.get_piece(row, col)
        if not isinstance(piece, King):
            return False
        # E1 to C1 (0, 4) to (0, 2). E1 to G1 (0, 4) to (0, 6)
        elif (row, col, dest_row, dest_col) not in [(0, 4, 0, 6), (0, 4, 0, 2), (7, 4, 7, 6), (7, 4, 7, 2)]:
            return False

        return True

    # Determines whether the castling is valid, according to the King's position
    def is_valid_castling(self, row: int, col: int, dest_row: int, dest_col: int) -> bool:
        if not self.is_castling(row, col, dest_row, dest_col):
            return False

        target_piece = self.chessboard.get_piece(row, col)
        if not isinstance(target_piece, King):
            return False

        # Letter is column, number is row
        rook_col = 7 if dest_col == 6 else 0    # dest_row is for the King, not the Rook
        rook = self.chessboard.get_piece(row, rook_col)
        if not isinstance(rook, Rook):
            return False

        # To prevent edge case: Opponent Rook comes to the position
        if rook.get_color() != target_piece.get_color():
            return False

        if not self.is_visible(row, col, dest_row, rook_col, target_piece):
            return False

        king_moved = storage.get_has_moved(storage.to_grid_data(row, col))
        # Impossible to be empty since already checked whether it is a rook
        rook_moved = storage.get_has_moved(storage.to_grid_data(row, rook_col))

        if rook_moved or king_moved:
            return False
        return True