import sqlite3

SEED = [
    ('Аня', 'Всем привет!'),
    ('Боря', 'Это первый чат на Flask'),
    ('Аня', 'Теперь у нас есть свои стили'),
    ('Боря', 'Свои сообщения подсвечиваются справа синим'),
    ('Аня', 'А чужие — серым слева'),
]


def init_db():
    conn = sqlite3.connect('chat.db')
    conn.executescript('''
        DROP TABLE IF EXISTS messages;
        CREATE TABLE messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            author TEXT NOT NULL,
            text TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    ''')
    conn.executemany(
        'INSERT INTO messages (author, text) VALUES (?, ?)',
        SEED,
    )
    conn.commit()
    conn.close()
    print('БД chat.db создана и заполнена примерным диалогом.')


if __name__ == '__main__':
    init_db()
