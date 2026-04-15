import random
import os
from flask import Flask, request, jsonify, session, render_template_string
from db_functions import connect_to_db, create_table, insert_result

app = Flask(__name__)
app.secret_key = os.urandom(24)

RANGE_MIN = 1
RANGE_MAX = 100
MAX_ATTEMPTS = 7

HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0"/>
  <title>Guessing Game</title>
  <style>
    *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

    :root {
      --bg:      #1a1a2e;
      --surface: #16213e;
      --accent:  #e94560;
      --accent2: #53c28b;
      --muted:   #0f3460;
      --text:    #eee;
      --subtext: #aaa;
      --warn:    #f5a623;
      --info:    #6ec6ff;
      --radius:  14px;
    }

    html { font-size: 16px; }

    body {
      font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
      background: var(--bg);
      color: var(--text);
      min-height: 100dvh;
      display: flex;
      flex-direction: column;
      align-items: center;
      padding: clamp(20px, 5vw, 48px) clamp(12px, 4vw, 24px) 40px;
      -webkit-text-size-adjust: 100%;
    }

    h1 {
      font-size: clamp(1.6rem, 6vw, 2.4rem);
      margin-bottom: 6px;
      color: var(--accent);
      letter-spacing: -0.5px;
    }

    .subtitle {
      color: var(--subtext);
      margin-bottom: clamp(20px, 5vw, 36px);
      font-size: clamp(0.85rem, 3vw, 1rem);
      text-align: center;
    }

    /* ── Card ── */
    .card {
      background: var(--surface);
      border-radius: var(--radius);
      padding: clamp(20px, 5vw, 32px);
      width: 100%;
      max-width: 460px;
      box-shadow: 0 8px 32px rgba(0,0,0,0.45);
    }

    /* ── Attempt dots ── */
    .attempts-bar {
      display: flex;
      gap: clamp(4px, 1.5vw, 8px);
      margin-bottom: 22px;
    }
    .dot {
      flex: 1;
      height: clamp(8px, 2vw, 11px);
      border-radius: 100px;
      background: var(--muted);
      transition: background 0.25s;
    }
    .dot.used      { background: var(--accent); }
    .dot.remaining { background: var(--accent2); }

    /* ── Hint ── */
    .hint {
      text-align: center;
      font-size: clamp(1.1rem, 4.5vw, 1.5rem);
      font-weight: 600;
      min-height: 2rem;
      margin-bottom: 20px;
      line-height: 1.3;
      transition: color 0.2s;
    }
    .hint.win  { color: var(--accent2); }
    .hint.loss { color: var(--accent);  }
    .hint.high { color: var(--warn);    }
    .hint.low  { color: var(--info);    }

    /* ── Input row ── */
    .input-row {
      display: flex;
      gap: 10px;
      margin-bottom: 14px;
    }

    input[type=number] {
      flex: 1;
      min-width: 0;
      padding: clamp(10px, 3vw, 14px) clamp(12px, 3vw, 18px);
      border-radius: 10px;
      border: 2px solid var(--muted);
      background: var(--muted);
      color: var(--text);
      font-size: clamp(1rem, 4vw, 1.15rem);
      outline: none;
      transition: border-color 0.2s;
      /* hide number spinners for cleaner mobile look */
      -moz-appearance: textfield;
    }
    input[type=number]::-webkit-inner-spin-button,
    input[type=number]::-webkit-outer-spin-button { -webkit-appearance: none; }
    input[type=number]:focus { border-color: var(--accent); }
    input[type=number]:disabled { opacity: 0.45; }

    button {
      padding: clamp(10px, 3vw, 14px) clamp(16px, 4vw, 24px);
      border: none;
      border-radius: 10px;
      background: var(--accent);
      color: #fff;
      font-size: clamp(0.9rem, 3.5vw, 1.05rem);
      font-weight: 700;
      cursor: pointer;
      white-space: nowrap;
      transition: background 0.18s, transform 0.1s, opacity 0.2s;
      -webkit-tap-highlight-color: transparent;
      touch-action: manipulation;
    }
    button:hover:not(:disabled) { background: #c73652; }
    button:active:not(:disabled) { transform: scale(0.96); }
    button:disabled { opacity: 0.4; cursor: default; }

    #new-game-btn {
      width: 100%;
      background: var(--accent2);
      margin-top: 10px;
      display: none;
    }
    #new-game-btn:hover:not(:disabled) { background: #3da870; }

    /* ── History ── */
    .history {
      width: 100%;
      max-width: 460px;
      margin-top: 28px;
    }
    .history h2 {
      font-size: clamp(0.85rem, 3vw, 1rem);
      color: var(--subtext);
      margin-bottom: 10px;
      text-transform: uppercase;
      letter-spacing: 0.06em;
    }

    .table-wrap { overflow-x: auto; -webkit-overflow-scrolling: touch; }

    table {
      width: 100%;
      border-collapse: collapse;
      font-size: clamp(0.8rem, 3vw, 0.92rem);
    }
    th {
      text-align: left;
      padding: 8px 10px;
      color: var(--subtext);
      border-bottom: 1px solid var(--muted);
      white-space: nowrap;
    }
    td {
      padding: 8px 10px;
      border-bottom: 1px solid var(--muted);
    }
    .win-badge  { color: var(--accent2); font-weight: 700; }
    .loss-badge { color: var(--accent);  font-weight: 700; }

    /* ── Responsive tweaks ── */
    @media (max-width: 360px) {
      .card { padding: 16px; }
    }
  </style>
</head>
<body>
  <h1>Guessing Game</h1>
  <p class="subtitle">Guess a number between 1 and 100 — you have 7 tries!</p>

  <div class="card">
    <div class="attempts-bar" id="attempts-bar">
      {% for i in range(7) %}
      <div class="dot remaining" id="dot-{{ i }}"></div>
      {% endfor %}
    </div>

    <div class="hint" id="hint">Make your first guess!</div>

    <div class="input-row">
      <input
        type="number"
        id="guess-input"
        min="1"
        max="100"
        placeholder="1 – 100"
        inputmode="numeric"
        pattern="[0-9]*"
        autocomplete="off"
      />
      <button id="guess-btn" onclick="submitGuess()">Guess</button>
    </div>
    <button id="new-game-btn" onclick="newGame()">New Game</button>
  </div>

  <div class="history">
    <h2>Recent Games</h2>
    <div class="table-wrap">
      <table>
        <thead>
          <tr><th>#</th><th>Answer</th><th>Result</th><th>Attempts</th></tr>
        </thead>
        <tbody id="history-body">
          {% for row in history %}
          <tr>
            <td>{{ row[0] }}</td>
            <td>{{ row[2] }}</td>
            <td class="{{ 'win-badge' if row[3] == 'Win' else 'loss-badge' }}">{{ row[3] }}</td>
            <td>{{ row[4] if row[4] is not none else '—' }}</td>
          </tr>
          {% endfor %}
        </tbody>
      </table>
    </div>
  </div>

  <script>
    let attempts = 0;
    const maxAttempts = {{ max_attempts }};

    const guessInput = document.getElementById('guess-input');
    const guessBtn   = document.getElementById('guess-btn');
    const newGameBtn = document.getElementById('new-game-btn');

    guessInput.addEventListener('keydown', e => {
      if (e.key === 'Enter') submitGuess();
    });

    // Auto-focus input on load (desktop); skip on touch to avoid unwanted keyboard pop-up
    if (!('ontouchstart' in window)) guessInput.focus();

    async function submitGuess() {
      const guess = parseInt(guessInput.value);
      if (isNaN(guess) || guess < 1 || guess > 100) {
        setHint('Enter a number between 1 and 100.', '');
        return;
      }

      guessBtn.disabled = true;
      let data;
      try {
        const res = await fetch('/guess', {
          method: 'POST',
          headers: {'Content-Type': 'application/json'},
          body: JSON.stringify({ guess })
        });
        data = await res.json();
      } catch (err) {
        setHint('Something went wrong. Try again.', 'loss');
        guessBtn.disabled = false;
        return;
      }
      guessBtn.disabled = false;

      attempts = data.attempts;
      updateBar(attempts);
      guessInput.value = '';

      if (data.status === 'win') {
        setHint(`Correct! It was ${data.secret}. Got it in ${data.attempts} attempt${data.attempts !== 1 ? 's' : ''}!`, 'win');
        endGame();
        addHistoryRow(data.id, data.secret, 'Win', data.attempts);
      } else if (data.status === 'loss') {
        setHint(`Out of attempts! The number was ${data.secret}.`, 'loss');
        endGame();
        addHistoryRow(data.id, data.secret, 'Loss', data.attempts);
      } else {
        setHint(data.hint === 'high' ? 'Too high! \u2191' : 'Too low! \u2193', data.hint);
        guessInput.focus();
      }
    }

    function setHint(text, cls) {
      const el = document.getElementById('hint');
      el.textContent = text;
      el.className = 'hint ' + cls;
    }

    function updateBar(used) {
      for (let i = 0; i < maxAttempts; i++) {
        document.getElementById('dot-' + i).className =
          'dot ' + (i < used ? 'used' : 'remaining');
      }
    }

    function endGame() {
      guessBtn.disabled = true;
      guessInput.disabled = true;
      newGameBtn.style.display = 'block';
    }

    async function newGame() {
      await fetch('/new-game', { method: 'POST' });
      attempts = 0;
      updateBar(0);
      setHint('Make your first guess!', '');
      guessBtn.disabled = false;
      guessInput.disabled = false;
      guessInput.value = '';
      newGameBtn.style.display = 'none';
      if (!('ontouchstart' in window)) guessInput.focus();
    }

    function addHistoryRow(id, secret, result, att) {
      const tbody = document.getElementById('history-body');
      const tr = document.createElement('tr');
      tr.innerHTML =
        `<td>${id}</td><td>${secret}</td>` +
        `<td class="${result === 'Win' ? 'win-badge' : 'loss-badge'}">${result}</td>` +
        `<td>${att}</td>`;
      tbody.insertBefore(tr, tbody.firstChild);
    }
  </script>
</body>
</html>
"""


def get_db():
    conn = connect_to_db()
    create_table(conn)
    return conn


@app.route("/")
def index():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM game_results ORDER BY id DESC LIMIT 20")
    history = cursor.fetchall()
    conn.close()
    if "secret" not in session:
        session["secret"] = random.randint(RANGE_MIN, RANGE_MAX)
        session["attempts"] = 0
    return render_template_string(HTML, history=history, max_attempts=MAX_ATTEMPTS)


@app.route("/guess", methods=["POST"])
def guess():
    data = request.get_json()
    guess_val = int(data["guess"])

    secret = session.get("secret", random.randint(RANGE_MIN, RANGE_MAX))
    attempts = session.get("attempts", 0) + 1
    session["attempts"] = attempts

    if guess_val == secret:
        conn = get_db()
        cursor = conn.cursor()
        insert_result(conn, guess_val, secret, "Win", attempts)
        cursor.execute("SELECT last_insert_rowid()")
        row_id = cursor.fetchone()[0]
        conn.close()
        session.pop("secret", None)
        session.pop("attempts", None)
        return jsonify(status="win", secret=secret, attempts=attempts, id=row_id)
    elif attempts >= MAX_ATTEMPTS:
        conn = get_db()
        cursor = conn.cursor()
        insert_result(conn, guess_val, secret, "Loss", attempts)
        cursor.execute("SELECT last_insert_rowid()")
        row_id = cursor.fetchone()[0]
        conn.close()
        session.pop("secret", None)
        session.pop("attempts", None)
        return jsonify(status="loss", secret=secret, attempts=attempts, id=row_id)
    else:
        hint = "high" if guess_val > secret else "low"
        return jsonify(status="playing", hint=hint, attempts=attempts)


@app.route("/new-game", methods=["POST"])
def new_game():
    session["secret"] = random.randint(RANGE_MIN, RANGE_MAX)
    session["attempts"] = 0
    return jsonify(ok=True)


if __name__ == "__main__":
    app.run(debug=True, port=5000)
