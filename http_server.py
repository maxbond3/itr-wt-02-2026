import logging
from collections.abc import Callable, Iterable
from typing import Any
from wsgiref.simple_server import make_server
from wsgiref.types import StartResponse, WSGIApplication, WSGIEnvironment

from blog.exceptions import HttpException
from blog.http.actions.action import Action
from blog.http.actions.users.create_user import CreateUser
from blog.http.actions.users.find_by_username import FindByUsername
from blog.http.request import Request
from blog.http.response import ErrorResponse
from bootstrap import build_container

container = build_container()
logger = container.get(logging.Logger)

routes: dict[str, dict[str, type[Action]]] = {
    "GET": {"/users/show": FindByUsername},
    "POST": {"/users/create": CreateUser},
}


def application(environ: WSGIEnvironment, start_response: StartResponse) -> Iterable[bytes]:
    request = Request(environ)

    try:
        method = request.method()
        path = request.path()
    except HttpException as error:
        logger.warning(str(error))
        return ErrorResponse(str(error)).send(start_response)

    if method not in routes or path not in routes[method]:
        message = f"Route not found: {method} {path}"
        logger.info(message)
        return ErrorResponse(message, status=404).send(start_response)

    try:
        action = container.get(routes[method][path])
        response = action.handle(request)
    except Exception as error:
        logger.exception("Unhandled error")
        return ErrorResponse(str(error), status=500).send(start_response)

    return response.send(start_response)


def log_requests(app: WSGIApplication, request_logger: logging.Logger) -> WSGIApplication:
    def wrapped(environ: WSGIEnvironment, start_response: StartResponse) -> Iterable[bytes]:
        captured_status = "500"

        def logging_start_response(
            status: str,
            headers: list[tuple[str, str]],
            exc_info: Any = None,
        ) -> Callable[[bytes], object]:
            nonlocal captured_status
            captured_status = status.split(" ", 1)[0]
            return start_response(status, headers, exc_info)

        try:
            return app(environ, logging_start_response)
        finally:
            method = environ.get("REQUEST_METHOD", "-")
            path = environ.get("PATH_INFO", "-")
            request_logger.info("%s %s %s", method, path, captured_status)

    return wrapped


if __name__ == "__main__":
    logged_app = log_requests(application, logger)
    with make_server("0.0.0.0", 8000, application) as server:
        print("Сервер запущен: http://localhost:8000")
        server.serve_forever()
