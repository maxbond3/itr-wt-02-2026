import pytest

from blog.exceptions import UserNotFoundException
from blog.person.name import Name
from blog.repositories.users.in_memory import InMemoryUsersRepository
from blog.user import User
from blog.uuid import UUID


def make_user(username: str = "ivan") -> User:
    return User(UUID.random(), username, Name("Иван", "Иванов"))


def test_it_saves_and_finds_user_by_uuid() -> None:
    repository = InMemoryUsersRepository()
    user = make_user()

    repository.save(user)

    assert repository.get(user.uuid) == user


def test_it_finds_user_by_username() -> None:
    repository = InMemoryUsersRepository()
    user = make_user("petr")

    repository.save(user)

    assert repository.get_by_username("petr") == user


def test_it_throws_an_exception_when_user_not_found() -> None:
    repository = InMemoryUsersRepository()
    missing_uuid = UUID.random()

    # Текст сообщения содержит только буквы, пробелы, двоеточие и дефисы (в UUID),
    # в нём нет спецсимволов регулярных выражений (., +, *, ?, [, ], (, )), поэтому re.escape не нужен.
    with pytest.raises(UserNotFoundException, match=f"User not found: {missing_uuid}"):
        repository.get(missing_uuid)


def test_it_throws_an_exception_when_user_not_found_by_username() -> None:
    repository = InMemoryUsersRepository()

    with pytest.raises(UserNotFoundException, match="User not found: nobody"):
        repository.get_by_username("nobody")
