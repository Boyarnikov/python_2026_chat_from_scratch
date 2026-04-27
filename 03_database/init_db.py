import sqlite3

# Примерные сообщения, которыми мы заполним свежую БД, чтобы на странице
# сразу было что показать — даже до того, как мы научимся их отправлять.
SEED = [
    'Всем привет!',
    'Это первый чат на Flask',
    'Сообщения теперь хранятся в SQLite',
    'Пока что их можно только читать',
    'На следующем шаге добавим форму отправки',
    'Последнее сообщение',
]


def init_db():
    conn = sqlite3.connect('chat.db')
    conn.executescript('''
        DROP TABLE IF EXISTS messages;
        CREATE TABLE messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            text TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    ''')
    conn.executemany(
        'INSERT INTO messages (text) VALUES (?)',
        [(t,) for t in SEED],
    )
    conn.commit()
    conn.close()
    print('БД chat.db создана и заполнена примерными сообщениями.')


if __name__ == '__main__':
    init_db()
