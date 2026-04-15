# Number Guessing Game

A number guessing game written in Python. Guess a number between 1 and 100 — you get 7 attempts. Play via the command line or the Flask web UI.

## Features

- Guess a random number between 1 and 100
- 7 attempts per game with "too high / too low" feedback
- Win/Loss outcome stored in a local SQLite database with attempt count
- Web UI (Flask) with attempt tracker, colour-coded hints, and live game history
- CLI fallback with play-again loop
- Separate database management utility

## Project Structure

```
my-python-project/
├── src/
│   ├── main.py          # CLI game entry point
│   ├── app.py           # Flask web UI
│   └── db_functions.py  # SQLite helpers (connect, insert, query, clear, drop)
├── CONTEXT.md           # Project context for AI-assisted development
├── game_results.db      # SQLite database (auto-created on first run)
└── requirements.txt
```

## Requirements

- Python 3.x
- Flask

## Installation

```bash
pip install -r requirements.txt
```

## Usage

### Web UI (recommended)

```bash
python src/app.py
```

Open [http://localhost:5000](http://localhost:5000) in your browser.

### CLI

```bash
python src/main.py
```

You will be prompted to guess a number between 1 and 100. The game gives you 7 attempts with high/low feedback, then asks if you want to play again.

### Manage the database

```bash
python src/db_functions.py
```

Options: query all results, query wins only, clear the table, drop the table.
