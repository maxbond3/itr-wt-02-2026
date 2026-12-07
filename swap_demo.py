from blog.person.name import Name
from blog.repositories.users.in_memory import InMemoryUsersRepository
from blog.repositories.users.interface import UserRepository
from blog.user import User
from blog.uuid import UUID

# Для переключения на SQLite достаточно раскомментировать 5 строки ниже и закомментировать InMemory:
# import sqlite3
# from blog.repositories.users.sqlite import SqliteUsersRepository
# from init_db import create_schema
# conn = sqlite3.connect(":memory:")
# create_schema(conn)

# Интерфейс UserRepository гарантирует, что любая его реализация предоставляет единый набор методов
# (save, get, get_by_username, delete, get_all) с одинаковыми сигнатурами и типами исключений,
# поэтому остальной код приложения работает с данными независимо от способа их хранения.

users_repository: UserRepository = InMemoryUsersRepository()
# users_repository: UserRepository = SqliteUsersRepository(conn)

if __name__ == "__main__":
    user1 = User(UUID.random(), "ivan_petrov", Name("Иван", "Петров"))
    user2 = User(UUID.random(), "anna_smirnova", Name("Анна", "Смирнова"))

    users_repository.save(user1)
    users_repository.save(user2)

    print("Пользователь ivan_petrov:", users_repository.get_by_username("ivan_petrov"))
    print("Пользователь anna_smirnova:", users_repository.get_by_username("anna_smirnova"))
