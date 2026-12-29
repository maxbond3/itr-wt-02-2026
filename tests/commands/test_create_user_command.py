import subprocess
import sys

import pytest

from blog.commands.arguments import Arguments
from blog.commands.create_user_command import CreateUserCommand
from blog.exceptions import ArgumentException, CommandException, UserNotFoundException
from blog.person.name import Name
from blog.repositories.users.dummy import DummyUsersRepository
from blog.repositories.users.interface import UsersRepository
from blog.user import User
from blog.uuid import UUID


class EmptyUsersRepository(UsersRepository):
    def __init__(self) -> None:
        self.saved: list[User] = []

    def save(self, user: User) -> None:
        self.saved.append(user)

    def get(self, uuid: UUID) -> User:
        raise UserNotFoundException("Not found")

    def get_by_username(self, username: str) -> User:
        raise UserNotFoundException("Not found")

    def delete(self, uuid: UUID) -> None: ...


class ExistingUserSpyRepository(UsersRepository):
    """Тестовый двойник: пользователь уже существует, но фиксирует все вызовы save."""

    def __init__(self) -> None:
        self.saved: list[User] = []

    def save(self, user: User) -> None:
        self.saved.append(user)

    def get(self, uuid: UUID) -> User:
        return User(uuid, "Ivan", Name("Ivan", "Ivanov"))

    def get_by_username(self, username: str) -> User:
        return User(UUID.random(), username, Name("Ivan", "Ivanov"))

    def delete(self, uuid: UUID) -> None: ...


def test_it_throws_an_exception_when_user_already_exists() -> None:
    command = CreateUserCommand(DummyUsersRepository())

    with pytest.raises(CommandException, match="User already exists: Ivan"):
        command.handle(Arguments({"username": "Ivan"}))


def test_it_does_not_save_anything_when_user_already_exists() -> None:
    repository = ExistingUserSpyRepository()
    command = CreateUserCommand(repository)

    with pytest.raises(CommandException, match="User already exists: Ivan"):
        command.handle(Arguments({"username": "Ivan", "first_name": "Ivan", "last_name": "Ivanov"}))

    assert repository.saved == []


def test_it_requires_first_name() -> None:
    command = CreateUserCommand(EmptyUsersRepository())

    with pytest.raises(ArgumentException, match="No such argument: first_name"):
        command.handle(Arguments({"username": "Ivan", "last_name": "Ivanov"}))


def test_it_requires_last_name() -> None:
    command = CreateUserCommand(EmptyUsersRepository())

    with pytest.raises(ArgumentException, match="No such argument: last_name"):
        command.handle(Arguments({"username": "Ivan", "first_name": "Ivan"}))


def test_it_save_user_to_repository() -> None:
    repository = EmptyUsersRepository()
    command = CreateUserCommand(repository)

    command.handle(Arguments({"username": "Ivan", "last_name": "Ivanov", "first_name": "Ivan"}))

    assert len(repository.saved) == 1
    assert repository.saved[0].username == "Ivan"
    assert str(repository.saved[0].name) == "Ivan Ivanov"


def test_it_exits_with_code_1_when_argument_is_missing_in_cli() -> None:
    result = subprocess.run(
        [sys.executable, "cli.py", "username=ivan_123"],
        check=False,
        capture_output=True,
        text=True,
    )

    assert result.returncode == 1
    assert "No such argument: first_name" in result.stdout
