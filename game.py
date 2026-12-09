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
            if opp.can_move(king.row, king.col) and self.is_visible(opp.row, opp.col, king.row, king.col, opp):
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

        # King cannot castle out of, through, or into check
        if self.is_in_check(target_piece.color):
            return False

        step_col = 5 if dest_col == 6 else 3
        for test_col in [step_col, dest_col]:
            self.chessboard.set_piece(row, col, None)
            self.chessboard.set_piece(row, test_col, target_piece)
            target_piece.row, target_piece.col = row, test_col

            in_check = self.is_in_check(target_piece.color)

            # Restore board state
            self.chessboard.set_piece(row, test_col, None)
            self.chessboard.set_piece(row, col, target_piece)
            target_piece.row, target_piece.col = row, col

            if in_check:
                return False

        return True

    # En passant, destination is for current piece, not target piece
    def is_enpassant(self, row: int, col: int, dest_row: int, dest_col: int) -> bool:
        piece = self.chessboard.get_piece(row, col)
        target = self.chessboard.get_piece(dest_row, dest_col)
        # Must be pawn
        if not isinstance(piece, Pawn):
            return False

        # Check diagonal direction or not
        if abs(dest_col - col) != 1:
            return False

        if piece.color == "white":
            # from 5 to 6, diagonally arrive at empty square
            return dest_row - row == 1 and target is None
        else:
            # black from 4 to 3
            return dest_row - row == -1 and target is None

    # Must be passing by the current pawn, and have just moved
    def is_valid_enpassant(self, row: int, col: int, dest_row: int, dest_col: int) -> bool:
        if not self.is_enpassant(row, col, dest_row, dest_col):
            return False

        piece = self.chessboard.get_piece(row, col)
        if not isinstance(piece, Pawn):
            raise ValueError("Piece selected for enpassant is not a Pawn!")

        # White pawn must be at 5 (4,n), black pawn at 4 (3,n)
        if (piece.color == "white" and row != 4) or (piece.color == "black" and row != 3):
            return False

        # Same row, adjacent column, column is same as the destination
        captured_pawn = self.chessboard.get_piece(row, dest_col)
        if not isinstance(captured_pawn, Pawn) or captured_pawn.color == piece.color:
            return False

        captured_position = storage.to_grid_data(row, dest_col)
        # Opponent pawn must have just moved on the previous turn
        if storage.get_last_move(captured_position) != self.movements - 1:
            return False

        # Opponent pawn must have advanced 2 squares in a single move
        previous_position = storage.get_previous_position(captured_position)
        if previous_position is None:
            return False
        previous_row = int(previous_position[1]) - 1
        return abs(row - previous_row) == 2

    def is_valid_move(self, row: int, col: int, dest_row: int, dest_col: int) -> bool:
        # Cannot move if it is not a valid square
        if not (is_valid_square(row, col) and is_valid_square(dest_row, dest_col)):
            return False
        if row == dest_row and col == dest_col:
            return False

        # Cannot move if it is not your turn
        piece = self.chessboard.get_piece(row, col)
        if piece is None or piece.color != self.turn:
            return False

        # Cannot move if the destination has a piece of the same color
        target = self.chessboard.get_piece(dest_row, dest_col)
        if target is not None and target.color == piece.color:
            return False

        # Special move: Castling
        if self.is_castling(row, col, dest_row, dest_col):
            return self.is_valid_castling(row, col, dest_row, dest_col)

        # Special move: En passant
        en_passant = False
        if self.is_enpassant(row, col, dest_row, dest_col):
            if not self.is_valid_enpassant(row, col, dest_row, dest_col):
                return False
            en_passant = True
        else:
            # Cannot move if it is not a valid move
            if not (piece.can_move(dest_row, dest_col) and self.is_visible(row, col, dest_row, dest_col, piece)):
                return False

        # Try the move on board to ensure player does not leave their own King in check
        captured_ep_pawn = self.chessboard.get_piece(row, dest_col) if en_passant else None

        self.chessboard.set_piece(row, col, None)
        self.chessboard.set_piece(dest_row, dest_col, piece)
        piece.row, piece.col = dest_row, dest_col
        if en_passant:
            self.chessboard.set_piece(row, dest_col, None)

        leaves_king_in_check = self.is_in_check(piece.color)

        # Rollback simulation
        self.chessboard.set_piece(row, col, piece)
        self.chessboard.set_piece(dest_row, dest_col, target)
        piece.row, piece.col = row, col
        if en_passant:
            self.chessboard.set_piece(row, dest_col, captured_ep_pawn)

        return not leaves_king_in_check

    def has_available_move(self):
        pieces = self.chessboard.get_pieces(self.turn)

        for piece in pieces:
            for col in range(8):
                for row in range(8):
                    if self.is_valid_move(piece.row, piece.col, row, col):
                        return True

        return False

    def is_checkmate(self):
        # No available move for current turn, in check, current turn lose
        if self.is_in_check(self.turn) and not self.has_available_move():
            self.checkmate = True
            return True
        return False

    def is_tie(self):
        # Repetition check
        if len(self.last_six_rounds) == 12:
            if (self.last_six_rounds[0:4] == self.last_six_rounds[4:8] and
                    self.last_six_rounds[4:8] == self.last_six_rounds[8:12]):
                self.tie = True
                return True

        # Current turn player has nowhere to go while other player is not checking
        if not self.is_in_check(self.turn) and not self.has_available_move():
            self.tie = True
            return True

        white_pieces = self.chessboard.get_pieces("white")
        black_pieces = self.chessboard.get_pieces("black")
        if len(white_pieces) == 1 and len(black_pieces) == 1:
            self.tie = True
            return True

        return False

    def apply_move(self, row: int, col: int, dest_row: int, dest_col: int, promotion_type: str = "Queen") -> None:
        if not self.is_valid_move(row, col, dest_row, dest_col):
            raise ValueError(f"Game: Invalid move from ({row}, {col}) to ({dest_row}, {dest_col})!")

        piece = self.chessboard.get_piece(row, col)
        target = self.chessboard.get_piece(dest_row, dest_col)
        old_pos = storage.to_grid_data(row, col)
        new_pos = storage.to_grid_data(dest_row, dest_col)

        # 1. Special move: Castling (move both King and Rook)
        if self.is_castling(row, col, dest_row, dest_col):
            rook_col = 7 if dest_col == 6 else 0
            new_rook_col = 5 if dest_col == 6 else 3
            rook = self.chessboard.get_piece(row, rook_col)

            # Move King
            self.chessboard.set_piece(row, col, None)
            self.chessboard.set_piece(dest_row, dest_col, piece)
            piece.row, piece.col = dest_row, dest_col
            storage.update_move(old_pos, new_pos, self.movements)

            # Move Rook
            old_rook_pos = storage.to_grid_data(row, rook_col)
            new_rook_pos = storage.to_grid_data(row, new_rook_col)
            self.chessboard.set_piece(row, rook_col, None)
            self.chessboard.set_piece(row, new_rook_col, rook)
            rook.row, rook.col = row, new_rook_col
            storage.update_move(old_rook_pos, new_rook_pos, self.movements)

        # 2. Special move: En passant (remove adjacent pawn, then advance pawn)
        elif self.is_enpassant(row, col, dest_row, dest_col):
            captured_pawn = self.chessboard.get_piece(row, dest_col)
            captured_pos = storage.to_grid_data(row, dest_col)

            captured_pawn.remove_piece()
            storage.remove_existing_piece(captured_pos)

            self.chessboard.set_piece(row, col, None)
            self.chessboard.set_piece(dest_row, dest_col, piece)
            piece.row, piece.col = dest_row, dest_col
            storage.update_move(old_pos, new_pos, self.movements)

        # 3. Standard move or capture
        else:
            if target is not None:
                target.remove_piece()
                storage.remove_existing_piece(new_pos)

            self.chessboard.set_piece(row, col, None)
            self.chessboard.set_piece(dest_row, dest_col, piece)
            piece.row, piece.col = dest_row, dest_col
            storage.update_move(old_pos, new_pos, self.movements)

            # Check for Pawn Promotion after moving to the final rank
            if isinstance(piece, Pawn) and (
                    (piece.color == "white" and dest_row == 7) or
                    (piece.color == "black" and dest_row == 0)
            ):
                piece.promotion(promotion_type)

        # 4. Update move history (keep last 12 half-moves for repetition tie check)
        self.last_six_rounds.append((row, col, dest_row, dest_col))
        if len(self.last_six_rounds) > 12:
            self.last_six_rounds.pop(0)

        # 5. Advance turn counter, switch player, and evaluate end-of-game flags
        self.movements += 1
        self.turn = "black" if self.turn == "white" else "white"
        self.is_checkmate()
        self.is_tie()

def load_game():
    new_game = Game()
    storage.initialize_board()

    while not new_game.checkmate and not new_game.tie:
        row = int(input("Enter starting row: "))
        col = int(input("Enter starting col: "))
        dest_row = int(input("Enter destination row: "))
        dest_col = int(input("Enter destination col: "))
        piece = new_game.chessboard.get_piece(row, col)

        if new_game.is_valid_move(row, col, dest_row, dest_col):
            if isinstance(piece, Pawn) and (
                (piece.color == "white" and dest_row == 7) or
                (piece.color == "black" and dest_row == 0)
            ):
                promo_type = input("Promote to (Queen/Rook/Bishop/Knight): ")
                new_game.apply_move(row, col, dest_row, dest_col, promotion_type=promo_type)
            else:
                new_game.apply_move(row, col, dest_row, dest_col)

            print("Move Applied Successfully!")
            print(new_game.last_six_rounds[-1])
            if new_game.checkmate:
                print("Checkmate!")
            if new_game.tie:
                print("Tie!")
        else:
            print("Move Applied Failed!")