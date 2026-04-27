import sqlite3
import threading

from flask import Flask, jsonify, render_template, request

app = Flask(__name__)
DB_PATH = 'chat.db'

# Условная переменная (Condition) — на ней «спят» висящие GET-запросы.
# Когда приходит новое сообщение, мы вызываем notify_all(), и все ждущие
# потоки одновременно просыпаются, читают БД и отдают ответ клиенту.
new_message_condition = threading.Condition()

# Сколько максимум держать запрос открытым. Если за это время никто ничего не
# написал, отдаём пустой ответ — клиент тут же создаст следующий запрос.
# Это защита от прокси/файрволов, которые любят рвать «слишком долгие» соединения.
LONG_POLL_TIMEOUT_SEC = 25


def get_messages(since=0):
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

    # Сначала проверяем БД — может, новые сообщения уже есть и ждать не нужно.
    messages = get_messages(since)
    if messages:
        return jsonify(messages)

    # Иначе блокируем поток до notify_all() из POST или до таймаута.
    with new_message_condition:
        new_message_condition.wait(timeout=LONG_POLL_TIMEOUT_SEC)

    # После пробуждения снова читаем — могли прийти новые сообщения.
    # Если по таймауту проснулись и новых нет, вернём [] — клиент сразу пойдёт на новый круг.
    return jsonify(get_messages(since))


@app.route('/api/messages', methods=['POST'])
def api_post_message():
    data = request.get_json(silent=True) or {}
    text = (data.get('text') or '').strip()
    if not text:
        return jsonify({'error': 'empty text'}), 400
    new_id = add_message(text)

    # Будим всех клиентов, которые сейчас висят на GET в ожидании сообщений.
    with new_message_condition:
        new_message_condition.notify_all()

    return jsonify({'id': new_id, 'text': text}), 201


if __name__ == '__main__':
    # threaded=True обязателен: иначе один висящий GET заблокирует весь сервер,
    # и POST-запросы не смогут пройти, чтобы кого-то разбудить.
    app.run(debug=True, port=5000, threaded=True)
