from blog.exceptions import AuthException, AuthTokenRepositoryException
from blog.http.actions.action import Action
from blog.http.auth.authentication import TokenAuthentication
from blog.http.auth.bearer_token_authentication import BearerTokenAuthentication
from blog.http.request import Request
from blog.http.response import ErrorResponse, Response, SuccessfulResponse
from blog.repositories.auth_tokens.interface import AuthTokensRepository


class Logout(Action):
    def __init__(
        self,
        token_authentication: TokenAuthentication,
        auth_tokens_repository: AuthTokensRepository,
    ) -> None:
        self._token_authentication = token_authentication
        self._auth_tokens_repository = auth_tokens_repository

    def handle(self, request: Request) -> Response:
        try:
            self._token_authentication.user(request)
        except AuthException as error:
            return ErrorResponse(str(error), status=401)

        token = request.header("Authorization").removeprefix(
            BearerTokenAuthentication.HEADER_PREFIX
        )

        try:
            self._auth_tokens_repository.delete(token)
        except AuthTokenRepositoryException as error:
            return ErrorResponse(str(error), status=401)

        return SuccessfulResponse()
