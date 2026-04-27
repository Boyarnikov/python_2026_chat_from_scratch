import sqlite3
import threading

from flask import Flask, jsonify, render_template, request

app = Flask(__name__)
DB_PATH = 'chat.db'

new_message_condition = threading.Condition()
LONG_POLL_TIMEOUT_SEC = 25

MAX_AUTHOR_LEN = 32
MAX_TEXT_LEN = 1000


def get_messages(since=0):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        'SELECT id, author, text, created_at FROM messages WHERE id > ? ORDER BY id',
        (since,),
    ).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def add_message(author, text):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.execute(
        'INSERT INTO messages (author, text) VALUES (?, ?)',
        (author, text),
    )
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()
    return new_id


@app.route('/')
def index():
    return render_template('index.html', messages=get_messages())


@app.route('/api/messages', methods=['GET'])
def api_get_messages():
    since = int(request.args.get('since', 0))

    messages = get_messages(since)
    if messages:
        return jsonify(messages)

    with new_message_condition:
        new_message_condition.wait(timeout=LONG_POLL_TIMEOUT_SEC)

    return jsonify(get_messages(since))


@app.route('/api/messages', methods=['POST'])
def api_post_message():
    data = request.get_json(silent=True) or {}
    # Имя и текст приходят от клиента — на всякий случай обрезаем длину,
    # чтобы один шутник не прислал мегабайт «А».
    author = (data.get('author') or '').strip()[:MAX_AUTHOR_LEN]
    text = (data.get('text') or '').strip()[:MAX_TEXT_LEN]
    if not author or not text:
        return jsonify({'error': 'author and text are required'}), 400
    new_id = add_message(author, text)

    with new_message_condition:
        new_message_condition.notify_all()

    return jsonify({'id': new_id, 'author': author, 'text': text}), 201


if __name__ == '__main__':
    app.run(debug=True, port=5000, threaded=True)
