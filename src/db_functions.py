import sqlite3  # Import the sqlite3 module

def connect_to_db():
    # Connect to the SQLite database (or create it if it doesn't exist)
    conn = sqlite3.connect('game_results.db')
    print("Connected to the database")
    return conn

def create_table(conn):
    # Create a table if it doesn't already exist
    with conn:
        conn.execute('''
            CREATE TABLE IF NOT EXISTS game_results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_guess INTEGER,
                random_number INTEGER,
                result TEXT,
                attempts INTEGER
            )
        ''')
    # Migrate: add attempts column if it was created by an older version
    try:
        conn.execute('ALTER TABLE game_results ADD COLUMN attempts INTEGER')
        conn.commit()
    except Exception:
        pass  # Column already exists
    print("Table ready")

def clear_table(conn):
    # Clear all data from the game_results table
    with conn:
        conn.execute('DELETE FROM game_results')
    print("Table cleared")

def delete_table(conn):
    # Delete the game_results table
    with conn:
        conn.execute('DROP TABLE IF EXISTS game_results')
    print("Table deleted")

def insert_result(conn, user_guess, random_number, result, attempts):
    # Insert a result into the table
    with conn:
        conn.execute('''
            INSERT INTO game_results (user_guess, random_number, result, attempts)
            VALUES (?, ?, ?, ?)
        ''', (user_guess, random_number, result, attempts))
    print("Result inserted")

def query_results(conn, x):
    cursor = conn.cursor()
    if x == 1:
        cursor.execute("SELECT * FROM game_results WHERE result = 'Win' ORDER BY id DESC")
    else:
        cursor.execute('SELECT * FROM game_results ORDER BY id DESC')
    rows = cursor.fetchall()
    print(f"{'ID':<5} {'Guess':<8} {'Answer':<8} {'Result':<8} {'Attempts'}")
    print("-" * 40)
    for row in rows:
        id_, guess, answer, result, *rest = row
        attempts = rest[0] if rest else "—"
        print(f"{id_:<5} {guess:<8} {answer:<8} {result:<8} {attempts}")

if __name__ == "__main__":
    conn = connect_to_db()  # Establish the database connection
    
    print("What would you like to do?")
    x = input("1. Clear table 2. Delete table? 3. Query Table?")  # Ask for user input and convert it to an integer
    if x == "1" or x.lower() == "clear table":
        clear_table(conn)  # Clear the table
    elif x == "2" or x.lower() == "delete table":
        delete_table(conn)  # Delete the table
    elif x == "3" or x.lower() == "query table":
        print("What would you like to query?")
        y = input("1. All Results? 2. Winners?")
        if y == "1" or y.lower() == "all results":
            query_results(conn,0)
        elif y == "2" or y.lower() == "winners":
            query_results(conn,1)
    else:
        print("Invalid choice.")

    conn.close()  # Close the database connection