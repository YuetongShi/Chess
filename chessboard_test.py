import pytest
from chessboard import ChessBoard, is_valid_square
from piece import King, Queen, Rook, Bishop, Knight, Pawn


@pytest.fixture
def empty_board():
    return ChessBoard()


@pytest.fixture
def full_board():
    board = ChessBoard()
    board.fill_board()
    return board


# 1. Test empty board initialization
def test_init_creates_empty_8x8_board(empty_board):
    for r in range(8):
        for c in range(8):
            assert empty_board.get_piece(r, c) is None
            assert empty_board.is_occupied(r, c) is False


# 2. Test fill_board piece placements and internal coordinates
def test_fill_board_starting_positions(full_board):
    # Kings
    white_king = full_board.get_piece(0, 4)
    black_king = full_board.get_piece(7, 4)
    assert isinstance(white_king, King) and white_king.color == "white"
    assert isinstance(black_king, King) and black_king.color == "black"

    # Queens
    assert isinstance(full_board.get_piece(0, 3), Queen)
    assert isinstance(full_board.get_piece(7, 3), Queen)

    # Rooks, Knights, Bishops (verify internal row/col match board indices!)
    expected_back_rank = [Rook, Knight, Bishop, Queen, King, Bishop, Knight, Rook]
    for col, piece_cls in enumerate(expected_back_rank):
        w_piece = full_board.get_piece(0, col)
        b_piece = full_board.get_piece(7, col)
        assert isinstance(w_piece, piece_cls)
        assert (w_piece.row, w_piece.col) == (0, col)
        assert isinstance(b_piece, piece_cls)
        assert (b_piece.row, b_piece.col) == (7, col)

    # Pawns
    for col in range(8):
        w_pawn = full_board.get_piece(1, col)
        b_pawn = full_board.get_piece(6, col)
        assert isinstance(w_pawn, Pawn) and w_pawn.color == "white"
        assert isinstance(b_pawn, Pawn) and b_pawn.color == "black"

    # Middle ranks must remain empty
    for r in range(2, 6):
        for c in range(8):
            assert not full_board.is_occupied(r, c)


# 3. Test set_piece, get_piece, and is_occupied
def test_set_and_get_piece(empty_board):
    rook = Rook("white", 3, 3, empty_board)
    empty_board.set_piece(3, 3, rook)

    assert empty_board.is_occupied(3, 3) is True
    assert empty_board.get_piece(3, 3) is rook

    # Clear square
    empty_board.set_piece(3, 3, None)
    assert empty_board.is_occupied(3, 3) is False
    assert empty_board.get_piece(3, 3) is None


# 4. Test get_pieces by color across all rows
def test_get_pieces_counts_all_16_per_side(full_board):
    white_pieces = full_board.get_pieces("white")
    black_pieces = full_board.get_pieces("black")

    assert len(white_pieces) == 16
    assert len(black_pieces) == 16
    assert all(p.color == "white" for p in white_pieces)
    assert all(p.color == "black" for p in black_pieces)


# 5. Test get_king happy path & fail-fast exception
def test_get_king_success_and_missing(full_board, empty_board):
    w_king = full_board.get_king("white")
    b_king = full_board.get_king("black")
    assert isinstance(w_king, King) and (w_king.row, w_king.col) == (0, 4)
    assert isinstance(b_king, King) and (b_king.row, b_king.col) == (7, 4)

    with pytest.raises(ValueError, match="King does not exist!"):
        empty_board.get_king("white")


# 6. Test is_valid_square boundary values
@pytest.mark.parametrize("row, col, expected", [
    (0, 0, True),
    (7, 7, True),
    (3, 4, True),
    (-1, 0, False),
    (0, -1, False),
    (8, 0, False),
    (0, 8, False),
])
def test_is_valid_square(row, col, expected):
    assert is_valid_square(row, col) is expected