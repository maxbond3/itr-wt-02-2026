import hashlib

from blog.person.name import Name
from blog.user import User
from blog.uuid import UUID


def make_user() -> User:
    return User.create_from("ivan", "secret", Name("Ivan", "Ivanov"))


def test_it_does_not_store_plain_password() -> None:
    user = make_user()

    assert user.hashed_password != "secret"
    parts = user.hashed_password.split("$")
    assert len(parts) == 6
    assert parts[0] == "scrypt"
    assert parts[1:4] == ["16384", "8", "1"]
    assert len(parts[4]) == 32
    assert len(parts[5]) == 128


def test_it_checks_password() -> None:
    user = make_user()

    assert user.check_password("secret") is True
    assert user.check_password("wrong") is False


def test_it_checks_legacy_sha256_password() -> None:
    uuid = UUID.random()
    legacy_hash = hashlib.sha256(f"{uuid}secret".encode()).hexdigest()
    user = User(uuid, "ivan", legacy_hash, Name("Ivan", "Ivanov"))

    assert user.check_password("secret") is True
    assert user.check_password("wrong") is False


def test_it_gives_different_hashes_for_same_password_of_different_users() -> None:
    assert make_user().hashed_password != make_user().hashed_password


def test_it_hides_password_hash_in_repr() -> None:
    user = make_user()

    assert user.hashed_password not in repr(user)
