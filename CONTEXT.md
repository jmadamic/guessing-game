# Project Context

## What this is
A number guessing game in Python. The player guesses a number between 1–100 with 7 attempts per game. Results (guess, answer, outcome, attempt count) are persisted to a local SQLite database.

## Entry points
| File | Purpose |
|------|---------|
| `src/main.py` | CLI game loop — prompts user, calls `play_game()`, saves result, asks to play again |
| `src/app.py` | Flask web UI on port 5000 — session-based game state, REST endpoints `/guess` and `/new-game` |
| `src/db_functions.py` | All SQLite logic — standalone script for DB management (query/clear/drop) |

## Key constants (defined in both main.py and app.py)
- `RANGE_MIN = 1`, `RANGE_MAX = 100`
- `MAX_ATTEMPTS = 7`

## Database schema (`game_results` table)
```sql
id           INTEGER PRIMARY KEY AUTOINCREMENT
user_guess   INTEGER   -- the player's last/winning/losing guess
random_number INTEGER  -- the secret number
result       TEXT      -- 'Win' or 'Loss'
attempts     INTEGER   -- how many guesses were made
```

## Flask session state (app.py)
- `session["secret"]` — the secret number for the current game
- `session["attempts"]` — how many guesses have been made this game

## REST API (app.py)
| Method | Route | Body / Response |
|--------|-------|-----------------|
| GET | `/` | Renders HTML page; initialises session if missing |
| POST | `/guess` | `{ guess: int }` → `{ status, hint, secret, attempts, id }` |
| POST | `/new-game` | — → `{ ok: true }`, resets session |

## Dependencies
- Python 3.x standard library (`random`, `sqlite3`, `os`)
- `Flask` (web UI only)

## Things to keep in mind
- The DB file `game_results.db` lives in the repo root, not inside `src/`. `db_functions.py` connects with a relative path — run scripts from the project root or adjust the path.
- `create_table` is idempotent (uses `CREATE TABLE IF NOT EXISTS`), safe to call every startup.
- `query_results(conn, 1)` returns wins; `query_results(conn, 0)` returns all rows, newest first.
