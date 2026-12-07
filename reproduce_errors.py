import sqlite3
import subprocess
import sys
from pathlib import Path

from blog.person.name import Name
from blog.repositories.users.interface import UserRepository
from blog.repositories.users.sqlite import SqliteUsersRepository
from blog.user import User
from blog.uuid import UUID
from init_db import create_schema


def demo_forgotten_commit() -> None:
    print("1. Забытий commit()")
    db_file = Path("temp_no_commit.sqlite")
    if db_file.exists():
        db_file.unlink()

    try:
        conn1 = sqlite3.connect(db_file)
        create_schema(conn1)
        user_id = str(UUID.random())
        conn1.execute(
            "INSERT INTO users (uuid, username, first_name, last_name) VALUES (?, ?, ?, ?)",
            (user_id, "ivan_ivanov", "Иван", "Иванов"),
        )
        conn1.close()

        conn2 = sqlite3.connect(db_file)
        row = conn2.execute("SELECT * FROM users WHERE uuid = :uuid", {"uuid": user_id}).fetchone()
        conn2.close()
        print(f"Результат чтение из нового соединение без commit(): {row!r}")
    finally:
        if db_file.exists():
            db_file.unlink()


def demo_duplicate_username() -> None:
    print("2. Повторный username (sqlite.IntegrityError)")
    conn = sqlite3.connect(":memory:")
    create_schema(conn)
    repo = SqliteUsersRepository(conn)

    repo.save(User(UUID.random(), "ivan_unique", Name("Иван", "Первый")))
    try:
        repo.save(User(UUID.random(), "ivan_unique", Name("Иван", "Второй")))
    except sqlite3.IntegrityError as error:
        print(f"{type(error).__name__}: {error}")
    finally:
        conn.close()


def demo_run_submodule_directly() -> None:
    print("3. Запуск python blog/uuid.py напрямую")
    result = subprocess.run(
        [sys.executable, "blog/uuid.py"], capture_output=True, text=True, check=False
    )
    print(result.stderr.strip())


def demo_no_such_table() -> None:
    print("4. Запрос к БД без таблицы (sqlite3.OperationalError)")
    conn = sqlite3.connect(":memory:")
    repo = SqliteUsersRepository(conn)
    try:
        repo.get_all()
    except sqlite3.OperationalError as error:
        print(f"{type(error).__name__}: {error}")
    finally:
        conn.close()


def demo_abstract_repository_instantiation() -> None:
    print("5. Создание экземпляра интерфейса UserRepository")
    try:
        UserRepository()
    except TypeError as error:
        print(f"{type(error).__name__}: {error}")


if __name__ == "__main__":
    demo_forgotten_commit()
    demo_duplicate_username()
    demo_run_submodule_directly()
    demo_no_such_table()
    demo_abstract_repository_instantiation()
