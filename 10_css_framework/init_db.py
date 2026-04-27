import sqlite3

SEED = [
    ('Аня', 'Всем привет!'),
    ('Боря', 'Это первый чат на Flask'),
    ('Аня', 'Теперь оформление берём из Bootstrap'),
    ('Боря', 'Своих CSS почти не пишем — только классы расставляем'),
    ('Аня', 'И сразу всё «прилично» выглядит'),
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
