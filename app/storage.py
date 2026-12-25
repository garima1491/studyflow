"""SQLite task persistence. One connection per operation."""
import sqlite3
from contextlib import closing
from pathlib import Path
from flask import current_app


def connect():
    path = Path(current_app.config['TASK_DATABASE'])
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    return db


def initialize():
    with closing(connect()) as db, db:
        db.execute('''CREATE TABLE IF NOT EXISTS tasks (
            id TEXT PRIMARY KEY, title TEXT NOT NULL, subject TEXT NOT NULL,
            priority TEXT NOT NULL, deadline TEXT NOT NULL, minutes INTEGER,
            completed INTEGER NOT NULL DEFAULT 0)''')


def unpack(row):
    if row is None:
        return None
    task = dict(row)
    task['completed'] = bool(task['completed'])
    return task


def list_tasks():
    with closing(connect()) as db:
        return [unpack(row) for row in db.execute('SELECT * FROM tasks ORDER BY rowid')]


def get_task(task_id):
    with closing(connect()) as db:
        return unpack(db.execute('SELECT * FROM tasks WHERE id = ?', (task_id,)).fetchone())


def save_task(task):
    with closing(connect()) as db, db:
        db.execute('''INSERT INTO tasks (id, title, subject, priority, deadline, minutes, completed)
            VALUES (:id, :title, :subject, :priority, :deadline, :minutes, :completed)
            ON CONFLICT(id) DO UPDATE SET title=excluded.title, subject=excluded.subject,
            priority=excluded.priority, deadline=excluded.deadline, minutes=excluded.minutes,
            completed=excluded.completed''', task)


def delete_task(task_id):
    with closing(connect()) as db, db:
        return db.execute('DELETE FROM tasks WHERE id = ?', (task_id,)).rowcount > 0
