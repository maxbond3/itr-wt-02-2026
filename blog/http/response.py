import json
from abc import ABC, abstractmethod
from http import HTTPStatus
from typing import Any
from wsgiref.types import StartResponse

# Дополнительные заголовки лучше передавать в конструктор ErrorResponse (или Response)
# и возвращать через переопределяемый метод headers(), а не в send(). В нашей архитектуре
# Action.handle() возвращает объект Response (именно его мы проверяем в юнит-тестах до вызова send()),
# поэтому хранение заголовков внутри самого объекта ответа сохраняет его самодостаточным
# и позволяет проверять заголовки в тестах без имитации WSGI-сервера.


class Response(ABC):
    SUCCESS: bool = True
    status: int = 200

    def body(self) -> bytes:
        data = {"success": self.SUCCESS} | self.payload()
        return json.dumps(data, ensure_ascii=False).encode("utf-8")

    def headers(self) -> list[tuple[str, str]]:
        return []

    def send(self, start_response: StartResponse) -> list[bytes]:
        body = self.body()
        response_headers = [
            ("Content-Type", "application/json; charset=utf-8"),
            ("Content-Length", str(len(body))),
            *self.headers(),
        ]
        start_response(
            f"{self.status} {HTTPStatus(self.status).phrase}",
            response_headers,
        )
        return [body]

    @abstractmethod
    def payload(self) -> dict[str, Any]: ...


class SuccessfulResponse(Response):
    SUCCESS = True

    def __init__(self, data: dict[str, Any] | None = None) -> None:
        self._data = data or {}

    def payload(self) -> dict[str, Any]:
        return {"data": self._data}


class ErrorResponse(Response):
    SUCCESS = False

    def __init__(
        self,
        reason: str = "Something goes wrong",
        status: int = 400,
        headers: dict[str, str] | None = None,
    ) -> None:
        self._reason = reason
        self.status = status
        self._headers = headers or {}

    def headers(self) -> list[tuple[str, str]]:
        return list(self._headers.items())

    def payload(self) -> dict[str, Any]:
        return {"reason": self._reason}
