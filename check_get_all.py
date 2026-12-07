import sqlite3

from blog.person.name import Name
from blog.repositories.users.in_memory import InMemoryUsersRepository
from blog.repositories.users.interface import UserRepository
from blog.repositories.users.sqlite import SqliteUsersRepository
from blog.user import User
from blog.uuid import UUID
from init_db import create_schema


def test_get_all_for_repo(repo_name: str, repo: UserRepository) -> None:
    print("Проверка get_all для:", repo_name)
    print("Пустой репозиторий:", repo.get_all())

    user1 = User(UUID.random(), "ivan_petrov", Name("Иван", "Петров"))
    user2 = User(UUID.random(), "anna_smirnova", Name("Анна", "Смирнова"))
    repo.save(user1)
    repo.save(user2)

    users = repo.get_all()
    print("После сохранение двух пользователей:", users)

    users.clear()
    print("После очистки внешнего списка в репозитории осталось:", len(repo.get_all()))


if __name__ == "__main__":
    test_get_all_for_repo("InMemoryUsersRepository", InMemoryUsersRepository())

    conn = sqlite3.connect(":memory:")
    create_schema(conn)
    test_get_all_for_repo("SqliteUsersRepository", SqliteUsersRepository(conn))
    conn.close()
