import pytest
from chessboard import *
from piece import *
import storage


@pytest.fixture
def board():
    return ChessBoard()


# 1. Base Piece validation & remove_piece
def test_piece_init_validation(board):
    with pytest.raises(ValueError, match="invalid color"):
        Rook("blue", 0, 0, board)
    with pytest.raises(ValueError, match="invalid row"):
        Rook("white", 8, 0, board)
    with pytest.raises(ValueError, match="invalid column"):
        Rook("white", 0, -1, board)
    with pytest.raises(ValueError, match="board not set"):
        Rook("white", 0, 0, None)


def test_remove_piece(board):
    # Piece remove, and square is cleared, and the return value is correct
    rook = Rook("white", 3, 4, board)
    board.set_piece(3, 4, rook)
    board.set_piece(7, 7, Rook("black", 7, 7, board))

    rook.remove_piece()
    assert board.get_piece(3, 4) is None
    assert board.get_piece(7, 7) is not None  # Ensure (-1, -1) wasn't touched!
    assert (rook.row, rook.col) == (-1, -1)


# 2. King movement & castling targets
def test_king_can_move(board):
    king = King("white", 0, 4, board)
    assert king.can_move(0, 4) is False  # Same square
    assert king.can_move(1, 4) is True   # 1 step vertical
    assert king.can_move(1, 5) is True   # 1 step diagonal
    assert king.can_move(0, 6) is True   # Kingside castling (G1)
    assert king.can_move(0, 2) is True   # Queenside castling (C1)
    assert king.can_move(2, 4) is False  # 2 steps forward invalid


# 3. Queen, Bishop, Rook valid moves
def test_sliding_pieces_can_move(board):
    queen = Queen("white", 3, 3, board)
    assert queen.can_move(3, 7) is True
    assert queen.can_move(6, 6) is True
    assert queen.can_move(5, 4) is False

    bishop = Bishop("black", 2, 2, board)
    assert bishop.can_move(5, 5) is True
    assert bishop.can_move(0, 4) is True
    assert bishop.can_move(2, 5) is False

    rook = Rook("white", 4, 4, board)
    assert rook.can_move(4, 0) is True
    assert rook.can_move(7, 4) is True
    assert rook.can_move(5, 5) is False


# 4. Knight all 8 directions
def test_knight_all_eight_jumps(board):
    knight = Knight("white", 4, 4, board)
    valid_jumps = [
        (6, 5), (6, 3), (2, 5), (2, 3),
        (5, 6), (5, 2), (3, 6), (3, 2)
    ]
    for r, c in valid_jumps:
        assert knight.can_move(r, c) is True

    assert knight.can_move(4, 4) is False
    assert knight.can_move(5, 5) is False


# 5. Pawn forward, double-step, and diagonal capture
def test_pawn_can_move(board):
    w_pawn = Pawn("white", 1, 3, board)
    assert w_pawn.can_move(2, 3) is True   # 1 step
    assert w_pawn.can_move(3, 3) is True   # 2 steps from start
    assert w_pawn.can_move(2, 4) is False  # Diagonal empty

    # Place enemy for diagonal capture & blocker in front
    board.set_piece(2, 4, Pawn("black", 2, 4, board))
    assert w_pawn.can_move(2, 4) is True

    board.set_piece(2, 3, Pawn("black", 2, 3, board))
    assert w_pawn.can_move(2, 3) is False  # Blocked forward

    b_pawn = Pawn("black", 6, 4, board)
    assert b_pawn.can_move(5, 4) is True
    assert b_pawn.can_move(4, 4) is True


# 6. Pawn promotion
def test_pawn_promotion(board, monkeypatch):
    calls = []
    monkeypatch.setattr(storage, "remove_existing_piece", lambda pos: calls.append(("remove", pos)))
    monkeypatch.setattr(storage, "insert_new_piece", lambda info: calls.append(("insert", info)))

    pawn = Pawn("white", 7, 4, board)
    board.set_piece(7, 4, pawn)

    with pytest.raises(Exception, match="King cannot be the result"):
        pawn.promotion("King")
    with pytest.raises(ValueError, match="invalid piece"):
        pawn.promotion("Dragon")

    pawn.promotion("Queen")
    promoted = board.get_piece(7, 4)
    assert isinstance(promoted, Queen)
    assert promoted.color == "white"
    assert calls == [
        ("remove", "E8"),
        ("insert", ["Queen", "white", "E8"]),
    ]