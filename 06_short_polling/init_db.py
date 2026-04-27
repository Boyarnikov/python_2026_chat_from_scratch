import sqlite3

SEED = [
    'Всем привет!',
    'Это первый чат на Flask',
    'Сообщения хранятся в SQLite',
    'Теперь две вкладки видят сообщения друг друга',
    'Браузер раз в 2 секунды спрашивает у сервера: «есть ли что новое?»',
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
