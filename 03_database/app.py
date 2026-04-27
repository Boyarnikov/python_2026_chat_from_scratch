import sqlite3

from flask import Flask, render_template

app = Flask(__name__)
DB_PATH = 'chat.db'


def get_messages():
    conn = sqlite3.connect(DB_PATH)
    # row_factory превращает строки результата в объекты, к которым можно обращаться
    # как к словарю: row['text'], а не row[1]. Удобно, когда колонок много.
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        'SELECT id, text, created_at FROM messages ORDER BY id'
    ).fetchall()
    conn.close()
    return [dict(row) for row in rows]


@app.route('/')
def index():
    return render_template('index.html', messages=get_messages())


if __name__ == '__main__':
    app.run(debug=True, port=5000)
