from flask import Flask, render_template

app = Flask(__name__)

# Захардкоженный список сообщений — на следующем шаге заменим его на чтение из SQLite
MESSAGES = [
    {'id': 1, 'text': 'Всем привет!'},
    {'id': 2, 'text': 'Это первый чат на Flask'},
    {'id': 3, 'text': 'Пока что сообщения захардкожены прямо в Python'},
    {'id': 4, 'text': 'А страница собирается из шаблона через Jinja2'},
]


@app.route('/')
def index():
    return render_template('index.html', messages=MESSAGES)


if __name__ == '__main__':
    app.run(debug=True, port=5000)
