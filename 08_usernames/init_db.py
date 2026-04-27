import sqlite3

# Теперь у каждого сообщения есть автор. Засеваем чат «диалогом» на двоих.
SEED = [
    ('Аня', 'Всем привет!'),
    ('Боря', 'Это первый чат на Flask'),
    ('Аня', 'Long polling уже работает'),
    ('Боря', 'И теперь у каждого есть имя'),
    ('Аня', 'Имя живёт в localStorage браузера'),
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
