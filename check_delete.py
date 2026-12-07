import sqlite3

from blog.exceptions import UserNotFoundException
from blog.person.name import Name
from blog.repositories.users.in_memory import InMemoryUsersRepository
from blog.repositories.users.interface import UserRepository
from blog.repositories.users.sqlite import SqliteUsersRepository
from blog.user import User
from blog.uuid import UUID
from init_db import create_schema


def test_delete_for_repo(repo_name: str, repo: UserRepository) -> None:
    print("Проверка delete для:", repo_name)
    user = User(UUID.random(), f"user_{str(UUID.random())[:6]}", Name("Иван", "Иванов"))
    repo.save(user)
    print("Сохранён:", repo.get(user.uuid))

    repo.delete(user.uuid)
    print("Пользователь удалён")

    try:
        repo.get(user.uuid)
    except UserNotFoundException as error:
        print("Ожидаемая ошибка при get после удаления:", error)

    try:
        repo.delete(user.uuid)
    except UserNotFoundException as error:
        print("Ожидаемая ошибка при удалении несуществующего UUID:", error)


if __name__ == "__main__":
    in_memory_repo = InMemoryUsersRepository()
    test_delete_for_repo("InMemoryUsersRepository", in_memory_repo)

    conn = sqlite3.connect(":memory:")
    create_schema(conn)
    sqlite_repo = SqliteUsersRepository(conn)
    test_delete_for_repo("SqliteUsersRepository", sqlite_repo)
    conn.close()
