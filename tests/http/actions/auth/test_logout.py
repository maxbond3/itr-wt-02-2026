import json
from datetime import UTC, datetime, timedelta

from blog.auth_token import AuthToken
from blog.http.actions.auth.logout import Logout
from blog.http.actions.posts.create_post import CreatePost
from blog.http.auth.bearer_token_authentication import BearerTokenAuthentication
from blog.person.name import Name
from blog.repositories.users.in_memory import InMemoryUsersRepository
from blog.user import User
from tests.fakes import InMemoryAuthTokensRepository, InMemoryPostsRepository
from tests.http.helpers import make_request

AUTH = {"Authorization": "Bearer good"}


def make_logout() -> tuple[Logout, BearerTokenAuthentication, InMemoryAuthTokensRepository]:
    users = InMemoryUsersRepository()
    user = User.create_from("ivan", "secret", Name("Ivan", "Ivanov"))
    users.save(user)

    tokens = InMemoryAuthTokensRepository()
    tokens.save(AuthToken("good", user.uuid, datetime.now(UTC) + timedelta(days=1)))

    auth = BearerTokenAuthentication(tokens, users)
    return Logout(auth, tokens), auth, tokens


def test_it_deletes_token_and_prevents_further_access() -> None:
    logout, auth, tokens = make_logout()

    response = logout.handle(make_request("POST", "/logout", headers=AUTH))

    assert response.status == 200
    assert json.loads(response.body()) == {"success": True, "data": {}}
    assert "good" not in tokens.tokens

    post_response = CreatePost(InMemoryPostsRepository(), auth).handle(
        make_request("POST", "/posts/create", body={"title": "T", "text": "X"}, headers=AUTH)
    )
    assert post_response.status == 401
    assert json.loads(post_response.body())["reason"] == "Bad token: [good]"


def test_it_returns_401_without_token() -> None:
    logout, _, _ = make_logout()

    response = logout.handle(make_request("POST", "/logout"))

    assert response.status == 401


def test_it_returns_401_on_repeated_logout() -> None:
    logout, _, _ = make_logout()
    logout.handle(make_request("POST", "/logout", headers=AUTH))

    second_response = logout.handle(make_request("POST", "/logout", headers=AUTH))

    assert second_response.status == 401
    assert json.loads(second_response.body())["reason"] == "Bad token: [good]"
