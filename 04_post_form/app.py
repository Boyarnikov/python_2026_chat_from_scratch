import sqlite3

from flask import Flask, redirect, render_template, request, url_for

app = Flask(__name__)
DB_PATH = 'chat.db'


def get_messages():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        'SELECT id, text, created_at FROM messages ORDER BY id'
    ).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def add_message(text):
    conn = sqlite3.connect(DB_PATH)
    conn.execute('INSERT INTO messages (text) VALUES (?)', (text,))
    conn.commit()
    conn.close()


@app.route('/')
def index():
    return render_template('index.html', messages=get_messages())


@app.route('/messages', methods=['POST'])
def post_message():
    text = (request.form.get('text') or '').strip()
    if text:
        add_message(text)
    # Pattern Post/Redirect/Get: после POST делаем редирект на GET-страницу,
    # чтобы перезагрузка (F5) не отправляла сообщение повторно.
    return redirect(url_for('index'))


if __name__ == '__main__':
    app.run(debug=True, port=5000)
