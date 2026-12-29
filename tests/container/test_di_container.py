import pytest

from blog.container.di_container import DIContainer
from blog.container.fixtures import (
    CircularA,
    ClassWithoutTypeHint,
    SomeClassDependingOnAnother,
    SomeClassWithDefault,
    SomeClassWithoutDependencies,
    SomeClassWithParameter,
    SomeClassWithStringAnnotation,
)
from blog.exceptions import NotFoundException
from blog.repositories.users.in_memory import InMemoryUsersRepository
from blog.repositories.users.interface import UsersRepository
from blog.repositories.users.sqlite import SqliteUsersRepository


def test_it_throws_an_exception_if_cannot_resolve_type() -> None:
    container = DIContainer()

    with pytest.raises(
        NotFoundException,
        match="Cannot resolve type: blog.repositories.users.interface.UsersRepository",
    ):
        container.get(UsersRepository)


def test_it_does_not_resolve_builtin_types() -> None:
    container = DIContainer()

    with pytest.raises(NotFoundException, match="Cannot resolve type: builtins.int"):
        container.get(SomeClassWithParameter)


def test_it_resolves_class_without_dependencies() -> None:
    container = DIContainer()

    assert isinstance(container.get(SomeClassWithoutDependencies), SomeClassWithoutDependencies)


def test_it_resolves_class_by_contract() -> None:
    container = DIContainer()
    container.bind(UsersRepository, InMemoryUsersRepository)

    assert isinstance(container.get(UsersRepository), InMemoryUsersRepository)


def test_it_returns_predefined_object() -> None:
    container = DIContainer()
    predefined = SomeClassWithParameter(12)
    container.bind(SomeClassWithParameter, predefined)

    assert container.get(SomeClassWithParameter) is predefined


def test_it_resolves_class_with_dependencies() -> None:
    container = DIContainer()
    value = 12
    container.bind(SomeClassWithParameter, SomeClassWithParameter(value))

    obj = container.get(SomeClassDependingOnAnother)

    assert isinstance(obj.one, SomeClassWithoutDependencies)
    assert obj.two.value == value


def test_it_resolves_string_annotations() -> None:
    container = DIContainer()

    obj = container.get(SomeClassWithStringAnnotation)

    assert isinstance(obj.dependency, SomeClassWithoutDependencies)


def test_it_uses_default_value_when_type_cannot_be_resolved() -> None:
    container = DIContainer()

    assert container.get(SomeClassWithDefault).value == 5


def test_it_reports_whether_it_has_type() -> None:
    container = DIContainer()

    assert container.has(SomeClassWithoutDependencies) is True
    assert container.has(UsersRepository) is False


def test_it_throws_exception_on_circular_dependency() -> None:
    container = DIContainer()

    with pytest.raises(
        NotFoundException,
        match="Circular dependency: CircularA -> CircularB -> CircularA",
    ):
        container.get(CircularA)


def test_it_clears_resolving_stack_after_circular_dependency_error() -> None:
    container = DIContainer()

    with pytest.raises(NotFoundException, match="Circular dependency:"):
        container.get(CircularA)

    assert isinstance(container.get(SomeClassWithoutDependencies), SomeClassWithoutDependencies)


def test_it_returns_false_from_has_on_circular_dependency() -> None:
    container = DIContainer()

    assert container.has(CircularA) is False


def test_it_resolves_singleton_as_the_same_instance() -> None:
    container = DIContainer()
    container.singleton(UsersRepository, InMemoryUsersRepository)

    first = container.get(UsersRepository)
    second = container.get(UsersRepository)

    assert isinstance(first, InMemoryUsersRepository)
    assert first is second


def test_it_resolves_regular_bind_as_different_instances() -> None:
    container = DIContainer()
    container.bind(UsersRepository, InMemoryUsersRepository)

    first = container.get(UsersRepository)
    second = container.get(UsersRepository)

    assert first is not second


def test_it_returns_true_from_has_for_bound_interface() -> None:
    container = DIContainer()
    container.bind(UsersRepository, InMemoryUsersRepository)

    assert container.has(UsersRepository) is True


def test_it_returns_false_from_has_when_bound_class_cannot_be_created() -> None:
    container = DIContainer()
    container.bind(UsersRepository, ClassWithoutTypeHint)

    assert container.has(UsersRepository) is False


def test_it_throws_not_found_exception_when_sqlite_connection_is_not_bound() -> None:
    container = DIContainer()

    with pytest.raises(NotFoundException, match="Cannot resolve type: sqlite3.Connection"):
        container.get(SqliteUsersRepository)
