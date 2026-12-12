# ♟️ Full-Stack Python Chess Engine

A complete, rule-accurate Chess engine built with **Python**, **SQLite (`sqlite3`)**, and **Pygame**. Designed with strict separation of concerns, fail-fast input validation, $O(1)$ piece-state persistence, and comprehensive unit testing.

> **Note:** Since GitHub Pages only hosts static files and cannot execute a Python backend, for a full gameplay demo in **JavaScript + JSON** with completely the same features, see **[here](https://yuetongshi.github.io/ChessGame/board.html)** (Repo: [ChessGame](https://github.com/YuetongShi/ChessGame)).
> 
> See [Developer's Notes](NOTES.md) for detailed architectural decisions, SQLite parameter traps, and edge-case debugging logs.


## ✨ Key Features & Architecture

### 1. Clean Modular Architecture (Zero Circular Imports)
* **`piece.py` (OOP Piece Hierarchy):** Encapsulates `Piece` and its six subclasses (`King`, `Queen`, `Rook`, `Bishop`, `Knight`, `Pawn`), handling piece-specific movement geometry and pawn promotion. Uses dependency injection (`board` reference) to prevent circular imports between `piece.py` and `chessboard.py`.
* **`chessboard.py` (In-Memory 8×8 State):** Manages the live `8x8` board matrix (`0`-indexed, mapping `(0, 0)` to `A1`), piece placement, color filtering, and king lookups.
* **`storage.py` (SQLite Persistence Layer):** Replaces slow $O(N)$ flat-file rewrites with indexed SQLite queries (`pieces` table). Stores human-readable algebraic coordinates (`'A1'`–`'H8'`) and normalized lowercase attributes (`'white'`/`'black'`), enabling $O(1)$ lookups for special-move prerequisites (`get_has_moved`, `get_last_move`, `get_previous_position`) and atomic move rollovers (`update_move`).
* **`game.py` (Rule Engine & State Machine):** Coordinates turn management, line-of-sight raycasting (`is_visible`), check simulation with board rollback, and end-of-game detection.


### 2. Complete Official Chess Rules
* **Special Moves:**
  * **Castling (Kingside & Queenside):** Verifies piece identity, color match, clear path across the full King-to-Rook span, unmoved status via SQLite, and ensures the King does not castle out of, through, or into check.
  * **En Passant:** Validates rank positioning, adjacent enemy pawn status, immediate previous-turn timing (`movements - 1`), and single-move two-square advancement via SQLite history.
  * **Pawn Promotion:** Supports promotion to `Queen`, `Rook`, `Bishop`, or `Knight` on the final rank with atomic delete-before-insert database synchronization.
* **Endgame Detection:** Automatically evaluates **Checkmate**, **Stalemate**, **Threefold Repetition** (via rolling 12 half-move history), and **Insufficient Material** (King vs. King).

### 3. Fail-Fast Validation & Unit test
* Every module enforces strict boundary and state checks at entry points, raising descriptive `ValueError` exceptions immediately rather than allowing silent state corruption.
* Pytest unit test is along with the original code and ensures accuracy

## 📂 Project Structure
```
Chess/
├── piece.py              # Piece base class & subclasses (King, Queen, Rook, Bishop, Knight, Pawn)
├── chessboard.py         # 8x8 ChessBoard state management & initial setup
├── game.py               # Core rule engine, move validation, special moves, endgame checks & CLI load_game()
├── storage.py            # SQLite database initialization, atomic updates & state queries
├── piece_test.py         # Pytest suite for piece movement, validation & promotion
├── chessboard_test.py    # Pytest suite for board initialization, lookups & boundaries
├── game_test.py          # Pytest suite for rule engine, special moves, endgame states & load_game()
├── Graphics/             # Piece sprite assets
├── NOTES.md              # Engineering log & debugging notes
└── README.md             # Project documentation
```

## 🚀 Getting Started
### What You Need
* Python 3.10+ (built and tested on Python 3.14; uses standard library sqlite3 with zero external runtime dependencies)

* Pytest (for running the unit test suites)

### Install pytest:

```
pip install pytest
```
### Run the Tests
To verify all board, piece, rule engine, and endgame conditions:
```
pytest
```
### Run the Game
Start an interactive terminal session via `load_game()` in `game.py`:

```
python -c "from game import load_game; load_game()"
```
