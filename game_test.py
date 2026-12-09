import pytest
from chessboard import *
from piece import *
import storage
from game import *  # Rename to `from game import Game, load_game` if renamed


@pytest.fixture
def empty_game(monkeypatch):
    """Game instance with an empty board and mocked storage layer."""
    g = Game()
    g.chessboard = ChessBoard()

    # Mock storage calls by default to avoid touching SQLite during unit tests
    monkeypatch.setattr(storage, "initialize_board", lambda *args, **kwargs: None)
    monkeypatch.setattr(storage, "update_move", lambda *args, **kwargs: None)
    monkeypatch.setattr(storage, "remove_existing_piece", lambda *args, **kwargs: None)
    monkeypatch.setattr(storage, "insert_new_piece", lambda *args, **kwargs: None)
    monkeypatch.setattr(storage, "get_has_moved", lambda *args, **kwargs: False)
    monkeypatch.setattr(storage, "get_last_move", lambda *args, **kwargs: None)
    monkeypatch.setattr(storage, "get_previous_position", lambda *args, **kwargs: None)
    return g


# 1. Line of sight (is_visible)
def test_is_visible(empty_game):
    board = empty_game.chessboard
    rook = Rook("white", 0, 0, board)
    knight = Knight("white", 0, 1, board)
    board.set_piece(0, 0, rook)
    board.set_piece(0, 1, knight)

    # Knight ignores blockers
    assert empty_game.is_visible(0, 1, 2, 2, knight) is True
    # Rook blocked horizontally by Knight at (0, 1)
    assert empty_game.is_visible(0, 0, 0, 4, rook) is False
    # Rook clear vertically
    assert empty_game.is_visible(0, 0, 5, 0, rook) is True


# 2. Check detection (is_in_check) & pin rollback in is_valid_move
def test_in_check_and_pinned_piece(empty_game):
    board = empty_game.chessboard
    w_king = King("white", 0, 4, board)
    w_rook = Rook("white", 1, 4, board)
    b_rook = Rook("black", 7, 4, board)
    b_king = King("black", 7, 0, board)

    board.set_piece(0, 4, w_king)
    board.set_piece(1, 4, w_rook)
    board.set_piece(7, 4, b_rook)
    board.set_piece(7, 0, b_king)

    # White Rook blocks the file, so King is safe
    assert empty_game.is_in_check("white") is False
    # Moving White Rook off the e-file exposes King -> illegal!
    assert empty_game.is_valid_move(1, 4, 1, 5) is False
    # Moving White Rook along the e-file keeps King shielded -> legal!
    assert empty_game.is_valid_move(1, 4, 3, 4) is True


# 3. Castling rules & edge cases
def test_castling_valid_and_edge_cases(empty_game, monkeypatch):
    board = empty_game.chessboard
    w_king = King("white", 0, 4, board)
    w_rook_k = Rook("white", 0, 7, board)
    w_rook_q = Rook("white", 0, 0, board)
    b_king = King("black", 7, 4, board)

    board.set_piece(0, 4, w_king)
    board.set_piece(0, 7, w_rook_k)
    board.set_piece(0, 0, w_rook_q)
    board.set_piece(7, 4, b_king)

    # Both kingside and queenside castling valid initially
    assert empty_game.is_valid_castling(0, 4, 0, 6) is True
    assert empty_game.is_valid_castling(0, 4, 0, 2) is True

    # Edge case: opponent Rook standing on A1 (0, 0) cannot be castled with
    board.set_piece(0, 0, Rook("black", 0, 0, board))
    assert empty_game.is_valid_castling(0, 4, 0, 2) is False
    board.set_piece(0, 0, w_rook_q)

    # Passing square f1 (0, 5) under attack by Black Rook -> blocks kingside castling
    board.set_piece(6, 5, Rook("black", 6, 5, board))
    assert empty_game.is_valid_castling(0, 4, 0, 6) is False
    board.set_piece(6, 5, None)

    # Moved flag in storage blocks castling
    monkeypatch.setattr(storage, "get_has_moved", lambda pos: pos == "H1")
    assert empty_game.is_valid_castling(0, 4, 0, 6) is False


# 4. En passant validation & execution
def test_enpassant_valid_and_apply(empty_game, monkeypatch):
    board = empty_game.chessboard
    board.set_piece(0, 4, King("white", 0, 4, board))
    board.set_piece(7, 4, King("black", 7, 4, board))

    w_pawn = Pawn("white", 4, 4, board)   # e5
    b_pawn = Pawn("black", 4, 3, board)   # d5 (just jumped from d7)
    board.set_piece(4, 4, w_pawn)
    board.set_piece(4, 3, b_pawn)

    empty_game.movements = 5
    monkeypatch.setattr(storage, "get_last_move", lambda pos: 4 if pos == "D5" else 0)
    monkeypatch.setattr(storage, "get_previous_position", lambda pos: "D7" if pos == "D5" else None)

    assert empty_game.is_valid_enpassant(4, 4, 5, 3) is True

    # Apply en passant and verify board updates
    empty_game.apply_move(4, 4, 5, 3)
    assert board.get_piece(5, 3) is w_pawn
    assert board.get_piece(4, 3) is None
    assert empty_game.turn == "black"
    assert empty_game.movements == 6

    # Invalid if enemy pawn only moved 1 square (e.g. from D6)
    board.set_piece(4, 4, w_pawn)
    w_pawn.row, w_pawn.col = 4, 4
    board.set_piece(4, 3, Pawn("black", 4, 3, board))
    empty_game.turn = "white"
    monkeypatch.setattr(storage, "get_previous_position", lambda pos: "D6")
    assert empty_game.is_valid_enpassant(4, 4, 5, 3) is False

# 5. Checkmate, Stalemate, and Repetition Tie
def test_endgame_conditions(empty_game):
    board = empty_game.chessboard

    # Stalemate (Black King trapped in corner, not in check)
    board.set_piece(7, 7, King("black", 7, 7, board))
    board.set_piece(5, 6, Queen("white", 5, 6, board))
    empty_game.turn = "black"
    assert empty_game.is_in_check("black") is False
    assert empty_game.is_checkmate() is False
    empty_game.tie = False

    # Checkmate (Back-rank / corner mate)
    board.set_piece(0, 0, None)
    board.set_piece(6, 6, Queen("white", 6, 6, board))
    board.set_piece(5, 5, King("white", 5, 5, board))
    assert empty_game.is_checkmate() is True

    # 3-fold repetition via last_six_rounds (12 half-moves)
    g2 = Game()
    cycle = [(0, 1, 2, 2), (7, 1, 5, 2), (2, 2, 0, 1), (5, 2, 7, 1)]
    g2.last_six_rounds = cycle * 3
    assert g2.is_tie() is True


# 6. apply_move castling & promotion integration
def test_apply_move_castling_and_promotion(empty_game):
    board = empty_game.chessboard
    w_king = King("white", 0, 4, board)
    w_rook = Rook("white", 0, 7, board)
    w_pawn = Pawn("white", 6, 0, board)
    b_king = King("black", 7, 4, board)

    board.set_piece(0, 4, w_king)
    board.set_piece(0, 7, w_rook)
    board.set_piece(6, 0, w_pawn)
    board.set_piece(7, 4, b_king)

    # Kingside castling moves both King and Rook
    empty_game.apply_move(0, 4, 0, 6)
    assert board.get_piece(0, 6) is w_king
    assert board.get_piece(0, 5) is w_rook
    assert empty_game.turn == "black"

    # Pawn promotion on rank 8
    empty_game.turn = "white"
    empty_game.apply_move(6, 0, 7, 0, promotion_type="Knight")
    promoted = board.get_piece(7, 0)
    assert isinstance(promoted, Knight)
    assert promoted.color == "white"


# 7. CLI load_game() end-to-end checkmate flow (Fool's Mate)
def test_load_game_fools_mate(monkeypatch, capsys):
    monkeypatch.setattr(storage, "initialize_board", lambda *args, **kwargs: None)
    monkeypatch.setattr(storage, "update_move", lambda *args, **kwargs: None)
    monkeypatch.setattr(storage, "remove_existing_piece", lambda *args, **kwargs: None)

    # Fool's Mate sequence + 1 invalid move to test failure branch
    inputs = iter([
        "0", "0", "0", "0",   # Invalid move
        "1", "5", "2", "5",   # White: f2 -> f3
        "6", "4", "4", "4",   # Black: e7 -> e5
        "1", "6", "3", "6",   # White: g2 -> g4
        "7", "3", "3", "7",   # Black: Qd8 -> h4# (Checkmate!)
    ])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    load_game()
    captured = capsys.readouterr().out
    assert "Move Applied Failed!" in captured
    assert "Move Applied Successfully!" in captured
    assert "Checkmate!" in captured