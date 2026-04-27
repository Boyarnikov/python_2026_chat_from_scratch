"""Пересоздаёт chat.db во всех шагах, где он используется (03–08).

Запуск:
    python reset_dbs.py

Каждый init_db.py запускается в своей папке — чтобы chat.db создавался именно там.
Если в папке нет init_db.py, она просто пропускается.
"""

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent

# На Windows stdout по умолчанию в cp1251 — для русского вывода
# и для совпадения с UTF-8-выводом дочерних процессов делаем reconfigure.
sys.stdout.reconfigure(encoding='utf-8')


def main():
    steps = sorted(p for p in ROOT.iterdir() if p.is_dir() and (p / 'init_db.py').exists())
    if not steps:
        print('Не нашёл ни одного init_db.py в подпапках.')
        return

    # PYTHONIOENCODING заставляет дочерний Python печатать в UTF-8,
    # иначе capture_output на Windows ловит cp1251 и UnicodeDecodeError.
    child_env = {**os.environ, 'PYTHONIOENCODING': 'utf-8'}

    for step in steps:
        print(f'[{step.name}] init_db.py ...', end=' ', flush=True)
        result = subprocess.run(
            [sys.executable, 'init_db.py'],
            cwd=step,
            capture_output=True,
            text=True,
            encoding='utf-8',
            env=child_env,
        )
        if result.returncode == 0:
            print('OK')
        else:
            print('FAIL')
            print(result.stdout)
            print(result.stderr, file=sys.stderr)
            sys.exit(result.returncode)

    print(f'\nГотово. Пересоздано БД: {len(steps)}.')


if __name__ == '__main__':
    main()
