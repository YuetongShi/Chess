# Developer's Notes 📝

## Starting with the Backend ⚙️
I started working on the backend first. At the beginning, I wanted to jump straight into building the chess board, but I quickly realized that I couldn't add actual chess pieces to it—I could only add plain strings. I knew that using raw strings would cause a lot of trouble and messy logic later on, so I had to rethink my approach and build proper piece objects first.

---
## Moving from Java & JS to Python 🐍
Switching to Python has been pretty uncomfortable because everything feels so different from Java. 
* **No upfront attributes:** In Python, you can't declare all your class attributes clearly at the top like in Java. Having them scattered inside methods makes the code harder to read, so I ended up having to use comments just to remind myself what attributes a class actually has. I guess I'll get used to it since JavaScript works in a similar way.
* **Muscle memory clashes:** Python's syntax really fights against my habits. Coming from JS and Java, I keep typing `//` for comments instead of `#`, and writing `this.` instead of `self.`. 
* **Forgetting `def`:** Because I've been writing so much JavaScript lately, I even forgot to type `def` the very first time I tried to define a method!

---
## Strict Input Validation & Be Aware of AI! 🛡️
I am very strict about blocking bad inputs right at the start (like checking `color`, `row`, and `col` in `Piece` before setting anything). I never return `None` when something goes wrong, because returning `None` is super misleading and hides bugs until much later.

* **Fail fast with clear errors:** Instead of letting bad data slip through, I immediately raise a `ValueError` that clearly says which class/file it came from and what went wrong (for example, `"Piece: invalid color!"`).
* **The problem with AI code:** If I leave this to AI, it usually just assigns the bad values anyway or quietly returns `None`. AI often lacks real awareness of code robustness and proper unit testing. 
* **Code review matters:** Catching these edge cases and designing safe checks is a huge part of why human code review is so important—and why I prefer not to rely on AI all the time.

---
## Avoiding Circular Imports & Python's Magic 🦆
While building `Piece` and `ChessBoard`, I ran into a classic design question: how does a `Piece` check the `Board` for obstacles without causing a circular import crash?

* **No mutual imports:** Unlike Java, importing `ChessBoard` inside `piece.py` while `chessboard.py` imports `Piece` triggers an immediate `ImportError`.
* **Pass the object, not the class:** I realized I don't need to import `ChessBoard` inside `piece.py` at all! Since the `Board` already exists at runtime when pieces are created or moved, I can just pass the `board` instance straight into `Piece` (e.g., `self.board`) and call `self.board.get_piece()` directly.
* **Dynamic typing magic:** Coming from Java, it feels wild that Python lets you call methods on an object without declaring its class upfront. As long as the object passed in at runtime actually has `get_piece()`, Python just runs it. To keep my strict validation rules, I just check `hasattr(board, "get_piece")` at the start instead of importing the class!

---
## Choosing Readability Over Numbers in the Database 🗄️
When I started setting up the SQLite database, I originally tried using numbers (like `1` and `2` for colors, or `0` and `1` for booleans) to represent piece data. However, I quickly realized that readability took a nosedive. Once there is a lot of data in the table, staring at raw numbers just confuses my brain and makes debugging way harder.

* **Switching to clear strings:** I decided to store actual readable names instead—using `'WHITE'` and `'BLACK'` for colors, `'True'` and `'False'` for `has_moved` (mapped with a simple dictionary), and `'A1'`-style coordinates instead of raw row/column numbers.
* **Database-level checks:** Even with strings, I still kept strict `CHECK` constraints in the SQL table (like `color IN ('WHITE', 'BLACK')`) so invalid text can never sneak in. Being able to open the database and immediately understand every row at a glance is a worth way more than saving a few bytes.

---
## Batch Inserting with Python's `executemany()` ⚡
Coming from writing raw SQL manually in PostgreSQL where you have to type out values one by one, discovering Python's `cursor.executemany()` felt like magic. 

* **Clean and fast:** I can just generate all 32 starting pieces using a simple Python loop into a list of tuples, and pass the whole list straight into `executemany()`. Python automatically handles all the formatting, quotes, and `None`-to-`NULL` conversions in one shot.
* **Safe resets:** I also added a `DELETE FROM pieces` step right before inserting so that restarting a game clears out the old board instead of duplicating the 32 pieces.

## Tracking Pieces Instead of Move History ♟️
When designing the database, my first instinct was to record a log of every single move made in the game. However, I quickly realized that a move-by-move history table creates way too many headaches for complex chess rules:

* **Castling confusion:** Every time a player tries to castle, the backend would have to scan backward through the entire move history just to check if the King or Rook ever moved—and it is way too easy to accidentally mix up the two Rooks!
* **Pawn promotion edge cases:** Tracking pawns that promote into Queens or Knights through a pure move log adds even more messy edge cases to trace.
* **Piece-centric state:** Switching to tracking the 32 individual pieces directly (with `initial_position`, `current_position`, `has_moved`, and `last_move` right on each piece's row) makes checking castling and board state instant and foolproof.

---
## Refactoring `update_piece` into `update_move` 🔄
While migrating the CSV update logic to SQLite, I realized a generic `update_piece` function taking a 4-element list (`[prev, new_cur, has_moved, last_move]`) was unnecessarily clunky and error-prone. Since insertion and deletion already have their own dedicated functions (`insert_new_piece` and `remove_existing_piece`), the only modification an existing piece ever undergoes is making a move.

* **Self-explanatory API:** I simplified the function signature to `update_move(old_position, new_position, last_move)`.
* **Atomic state rollover:** Instead of forcing the caller to calculate and pass `previous_position` and `'True'` manually, SQLite handles it atomically in a single `UPDATE` statement (`SET previous_position = current_position, current_position = ?, has_moved = 'True', last_move = ?`). This completely eliminates state desync bugs.

---
## Pawn Promotion & Operation Ordering Traps 👑🐛
Implementing `promotion()` was a great reminder that keeping in-memory state (`Board`) and database state (`SQLite`) in sync requires strict operation ordering:

* **Color-aware promotion ranks:** White and black pawns promote on opposite edges of the board (`row == 7` vs. `row == 0`). Checking both explicitly prevents black pawns from getting stuck at the finish line.
* **Delete before insert (`remove` -> `insert`):** In memory, `board.set_piece()` simply overwrites the pawn object at that square. In SQLite, however, `remove_existing_piece()` deletes rows matching `current_position`. Calling `insert_new_piece()` *before* `remove_existing_piece()` temporarily creates two rows sharing the same square—causing the subsequent delete to wipe out both the old pawn and the newly promoted queen! Always remove the pawn first, then insert the promoted piece.

---
## The "Impostor Rook" Castling Edge Case 🏰🕵️
While reviewing `is_valid_castling()`, I stumbled across a sneaky edge case: checking `isinstance(rook, Rook)` and `has_moved == False` at the corner square (`A1`/`H1` or `A8`/`H8`) isn't quite enough on its own.

* **The loophole:** If the original rook gets captured and a pawn later promotes into a brand-new `Rook` on that corner square, its `has_moved` flag in SQLite defaults to `False`—even if it belongs to the opponent! Because the old csv version can only promote to Queen.
* **The fix:** Added an explicit color match (`rook.get_color() == target_piece.get_color()`) right after checking the piece type. Combined with `is_visible()` checking the full span between the King and the corner Rook (covering all three squares on queenside castling), the castling validation is now completely airtight.

---
## The "Teleporting King" Bug in Castling & Move Validation (`piece.py` & `game.py`)

* **Situation:** During endgame checkmate unit tests (`test_endgame_conditions`), a Black King cornered at `H8` `(7, 7)` with zero adjacent escape squares unexpectedly escaped to `C8` `(7, 2)`—five squares away—causing `is_checkmate()` to return `False`.
* **Root Cause (Two-Layer Logic Gap):**
  1. **Unconstrained Destination Whitelist in `King.can_move()`:** Castling targets were originally checked using only `(self.color, dest_row, dest_col)` without verifying the King's starting square `(self.row, self.col)`. Consequently, `King.can_move(7, 2)` returned `True` regardless of where the Black King actually stood on the board.
  2. **Fallthrough in `Game.is_valid_move()`:** When `is_valid_move(7, 7, 7, 2)` evaluated the move, `self.is_castling(7, 7, 7, 2)` correctly returned `False` (since the King was not on `E8` `(7, 4)`). However, instead of rejecting the castling-only square, execution fell through to the standard move branch, where `King.can_move(7, 2)` returned `True` and `is_visible()` saw an empty rank—allowing a 5-square horizontal teleport.
* **Fix:** Replaced the 3-tuple castling target check in `King.can_move()` with an explicit 5-tuple origin-to-destination whitelist `(self.color, self.row, self.col, dest_row, dest_col)` so castling geometry is strictly bound to `E1` `(0, 4)` and `E8` `(7, 4)`.
* **Gain:** Never rely on downstream validators (`is_castling`) to compensate for overly permissive geometry in base `can_move()` methods. Always bind special-move geometry to both origin and destination coordinates, and print allowed moves immediately when an endgame assertion fails.

---
## Never Blindly Trust AI-Generated Code 🤖⚠️
Never paste AI-generated code into your codebase without reading and verifying every single line against your own project conventions first.

* **AI amnesia:** Even when you define clear, consistent rules across your entire project—like keeping all piece colors strictly lowercase (`"white"` / `"black"`)—an AI will "happily" ignore your existing codebase and follow its own uppercase defaults (`"WHITE"` / `"BLACK"`), introducing the most trivial, avoidable bugs into your database constraints and logic.
* **You are the source of truth:** Treat AI as a brainstorming rubber duck, not an autopilot. Always audit generated snippets against your actual schema and naming conventions before letting them touch your files.
