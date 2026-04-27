import sqlite3

from flask import Flask, jsonify, render_template, request

app = Flask(__name__)
DB_PATH = 'chat.db'


def get_messages(since=0):
    # since — id последнего сообщения, которое клиент уже видел.
    # Возвращаем только то, что новее.
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        'SELECT id, text, created_at FROM messages WHERE id > ? ORDER BY id',
        (since,),
    ).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def add_message(text):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.execute('INSERT INTO messages (text) VALUES (?)', (text,))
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
    return jsonify(get_messages(since))


@app.route('/api/messages', methods=['POST'])
def api_post_message():
    data = request.get_json(silent=True) or {}
    text = (data.get('text') or '').strip()
    if not text:
        return jsonify({'error': 'empty text'}), 400
    new_id = add_message(text)
    return jsonify({'id': new_id, 'text': text}), 201


if __name__ == '__main__':
    app.run(debug=True, port=5000)
