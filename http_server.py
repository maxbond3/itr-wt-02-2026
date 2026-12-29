import logging
import sqlite3
from collections.abc import Iterable
from pathlib import Path
from wsgiref.simple_server import make_server
from wsgiref.types import StartResponse, WSGIEnvironment

from blog.exceptions import HttpException
from blog.http.actions.action import Action
from blog.http.actions.users.create_user import CreateUser
from blog.http.actions.users.delete_user import DeleteUser
from blog.http.actions.users.find_by_username import FindByUsername
from blog.http.request import Request
from blog.http.response import ErrorResponse
from blog.repositories.users.sqlite import SqliteUsersRepository

logger = logging.getLogger(__name__)

connection = sqlite3.connect(Path(__file__).parent / "blog.sqlite")
users_repository = SqliteUsersRepository(connection)

routes: dict[str, dict[str, Action]] = {
    "GET": {"/users/show": FindByUsername(users_repository)},
    "POST": {"/users/create": CreateUser(users_repository)},
    "DELETE": {"/users/delete": DeleteUser(users_repository)},
}


def application(environ: WSGIEnvironment, start_response: StartResponse) -> Iterable[bytes]:
    request = Request(environ)

    try:
        method = request.method()
        path = request.path()
    except HttpException as error:
        return ErrorResponse(str(error)).send(start_response)

    if method in routes and path in routes[method]:
        try:
            response = routes[method][path].handle(request)
        except Exception:
            logger.exception("Unhandled error while processing %s %s", method, path)
            return ErrorResponse("Internal server error", status=500).send(start_response)
        return response.send(start_response)

    allowed_methods = [route_method for route_method, paths in routes.items() if path in paths]
    if allowed_methods:
        return ErrorResponse(
            f"Method not allowed: {method} {path}",
            status=405,
            headers={"Allow": ", ".join(allowed_methods)},
        ).send(start_response)

    return ErrorResponse(f"Route not found: {method} {path}", status=404).send(start_response)


if __name__ == "__main__":
    with make_server("0.0.0.0", 8000, application) as server:
        print("Сервер запущен: http://localhost:8000")
        server.serve_forever()
