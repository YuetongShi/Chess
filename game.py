from chessboard import *
from piece import *
from storage import *

class Game:
    def __init__(self):
        self.chessboard = ChessBoard()
        self.turn = "white"
        self.chessboard.fill_board()
        self.checkmate = False
        self.tie = False
        self.last_six_rounds = []   # To judge whether it ties due to repetition
        self.movements = 0  # number of moves that have successfully finished

    def is_castling(self, row, col, dest_row, dest_col):
        # only to judge is it a castling move, does not consider valid or not
        piece = self.chessboard.get_piece(row, col)
        if not isinstance(piece, King):
            return False
        # E1 to C1 (0, 4) to (0, 2). E1 to G1 (0, 4) to (0, 6)
        elif (row, col, dest_row, dest_col) not in [(0, 4, 0, 6), (0, 4, 0, 2), (7, 4, 7, 6), (7, 4, 7, 2)]:
            return False

        return True