import io
import json
from typing import Any
from wsgiref.util import setup_testing_defaults

from blog.http.actions.users.create_user import CreateUser
from blog.repositories.users.in_memory import InMemoryUsersRepository
from http_server import application
from tests.http.helpers import make_request


def make_environ(method: str = "GET", path: str = "/", query: str = "") -> dict[str, Any]:
    environ: dict[str, Any] = {
        "REQUEST_METHOD": method,
        "PATH_INFO": path,
        "QUERY_STRING": query,
        "CONTENT_LENGTH": "0",
        "wsgi.input": io.BytesIO(b""),
    }
    setup_testing_defaults(environ)
    return environ


# Побочный эффект импорта http_server: на уровне модуля сразу выполняется
# sqlite3.connect(... / "blog.sqlite") и создаётся глобальный SqliteUsersRepository,
# привязанный к реальному файлу БД. Из-за этого тесты маршрутов с БД меняют общий файл
# и зависят друг от друга (нарушается изоляция).
# Способ изоляции: вынести сборку приложения в фабрику create_app(users_repository)
# или подменять routes / users_repository в тесте (monkeypatch) на InMemoryUsersRepository.
def test_it_returns_404_for_unknown_route() -> None:
    captured: list[tuple[str, list[tuple[str, str]]]] = []

    def fake_start_response(
        status: str, headers: list[tuple[str, str]], exc_info: Any = None
    ) -> Any:
        captured.append((status, headers))

    body_chunks = application(make_environ("GET", "/nothing"), fake_start_response)
    body = b"".join(body_chunks)

    assert len(captured) == 1
    status, headers = captured[0]
    assert status == "404 Not Found"
    assert ("Content-Type", "application/json; charset=utf-8") in headers
    assert json.loads(body) == {"success": False, "reason": "Route not found: GET /nothing"}


def test_it_returns_405_with_allow_header_for_wrong_method() -> None:
    captured: list[tuple[str, list[tuple[str, str]]]] = []

    def fake_start_response(
        status: str, headers: list[tuple[str, str]], exc_info: Any = None
    ) -> Any:
        captured.append((status, headers))

    body_chunks = application(
        make_environ("POST", "/users/show", query="username=ivan"),
        fake_start_response,
    )
    body = b"".join(body_chunks)

    assert len(captured) == 1
    status, headers = captured[0]
    assert status == "405 Method Not Allowed"
    assert ("Allow", "GET") in headers
    assert ("Content-Type", "application/json; charset=utf-8") in headers
    assert json.loads(body) == {"success": False, "reason": "Method not allowed: POST /users/show"}


def test_it_rejects_non_string_fields_in_create_user() -> None:
    action = CreateUser(InMemoryUsersRepository())

    resp_int = action.handle(
        make_request(
            "POST", "/users/create", body={"username": 5, "first_name": "A", "last_name": "B"}
        )
    )
    resp_list = action.handle(
        make_request(
            "POST", "/users/create", body={"username": ["a"], "first_name": "A", "last_name": "B"}
        )
    )

    assert resp_int.status == 400
    assert json.loads(resp_int.body()) == {
        "success": False,
        "reason": "Field must be a string: username",
    }
    assert resp_list.status == 400
    assert json.loads(resp_list.body()) == {
        "success": False,
        "reason": "Field must be a string: username",
    }
