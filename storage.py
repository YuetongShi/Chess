import sqlite3

piece_names = ['Rook', 'Knight', 'Bishop', 'Queen', 'King', 'Bishop', 'Knight', 'Rook']
grid_letters = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H']
bool_map = {'True': True, 'False': False}
letters = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H']

# 1. Convert axis to grid data, for example: (0,0) to A1, (5, 2) to F3
def to_grid_data(row: int, col: int) -> str:
    return letters[col] + str(row + 1)

# Initialization of the board database
def initialize_board(db_path: str = "chess_storage.db"):
    # Use context manager to automatically commit transactions or rollback on error
    with sqlite3.connect(db_path) as connector:
        cursor = connector.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS pieces (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,                            -- e.g., 'Pawn', 'Rook', 'King'
                color TEXT NOT NULL CHECK (color IN ('WHITE', "BLACK')),
                initial_position TEXT NOT NULL,                -- Grid format from to_grid_data, e.g., 'A1'
                previous_position TEXT DEFAULT NULL,           -- NULL if the piece has not moved yet
                current_position TEXT NOT NULL,                -- Current grid position, e.g., 'E4'
                has_moved TEXT NOT NULL CHECK (has_moved IN ('True', 'False')),
                last_move INTEGER NOT NULL DEFAULT 0           -- Turn number of the last move (0 if never moved)
            );
        """)

        # 2. Clear old data for each gameplay
        cursor.execute("""
            DELETE FROM pieces; 
        """)

        # 3. Prepare all 32 pieces in a list
        initial_pieces = []
        for col in range(8):
            # White back rank (row 0) & pawns (row 1)
            w_back = to_grid_data(0, col)
            w_pawn = to_grid_data(1, col)
            initial_pieces.append((piece_names[col], 'WHITE', w_back, None, w_back, 'False', 0))
            initial_pieces.append(('Pawn', 'WHITE', w_pawn, None, w_pawn, 'False', 0))

            # Black back rank (row 7) & pawns (row 6)
            b_back = to_grid_data(7, col)
            b_pawn = to_grid_data(6, col)
            initial_pieces.append((piece_names[col], 'BLACK', b_back, None, b_back, 'False', 0))
            initial_pieces.append(('Pawn', 'BLACK', b_pawn, None, b_pawn, 'False', 0))

        # 4. Insert all 32 rows at once
        cursor.executemany("""
                    INSERT INTO pieces (name, color, initial_position, previous_position, current_position, has_moved, last_move)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, initial_pieces)

# Add a piece to the board, mostly used for promotion, different from add_piece
def insert_new_piece(piece_info: list, db_path: str = "chess_storage.db"):
    # piece_info is a list consisting of name, color and initial position
    if len(piece_info) != 3:
        raise ValueError('Storage: Piece info must have exactly 3 elements to be inserted')

    piece_line = piece_info[:]   # shallow copy to prevent accident
    piece_info.append(None)     # previous position
    piece_info.append(piece_line[2])    # current position
    piece_info.append('False')     # has_moved, default is False
    piece_info.append(0)    # last_move, default is zero

    # Connect SQL
    with sqlite3.connect(db_path) as connector:
        cursor = connector.cursor()
        cursor.execute("""
                       INSERT INTO pieces (name, color, initial_position, previous_position, current_position, has_moved, last_move)
                       VALUES (?, ?, ?, ?, ?, ?, ?)
                       """, piece_info)

# Remove an existing piece, used for capture and promotion
def remove_existing_piece(position: str, db_path: str = "chess_storage.db"):
    # Check position format before touching the database
    if len(position) != 2:
        raise ValueError(f"Storage: Invalid position '{position}' to remove!")

    with sqlite3.connect(db_path) as connector:
        cursor = connector.cursor()
        cursor.execute("""
            DELETE FROM pieces
            WHERE current_position = ?
        """, (position,))

        # Fail fast if no piece was actually at that position
        if cursor.rowcount == 0:
            raise ValueError(f"Storage: No piece found at position '{position}' to remove!")