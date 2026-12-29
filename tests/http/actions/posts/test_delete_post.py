import json
from datetime import UTC, datetime, timedelta

import pytest

from blog.auth_token import AuthToken
from blog.exceptions import PostNotFoundException
from blog.http.actions.posts.delete_post import DeletePost
from blog.http.auth.bearer_token_authentication import BearerTokenAuthentication
from blog.person.name import Name
from blog.post import Post
from blog.repositories.users.in_memory import InMemoryUsersRepository
from blog.user import User
from blog.uuid import UUID
from tests.fakes import InMemoryAuthTokensRepository, InMemoryPostsRepository
from tests.http.helpers import make_request

AUTHOR_AUTH = {"Authorization": "Bearer author_token"}
OTHER_AUTH = {"Authorization": "Bearer other_token"}


def make_setup() -> tuple[DeletePost, InMemoryPostsRepository, Post]:
    users = InMemoryUsersRepository()
    author = User.create_from("ivan", "secret", Name("Ivan", "Ivanov"))
    other = User.create_from("petr", "secret", Name("Petr", "Petrov"))
    users.save(author)
    users.save(other)

    tokens = InMemoryAuthTokensRepository()
    tokens.save(AuthToken("author_token", author.uuid, datetime.now(UTC) + timedelta(days=1)))
    tokens.save(AuthToken("other_token", other.uuid, datetime.now(UTC) + timedelta(days=1)))

    posts = InMemoryPostsRepository()
    post = Post(UUID.random(), author.uuid, "Title", "Body")
    posts.save(post)

    action = DeletePost(posts, BearerTokenAuthentication(tokens, users))
    return action, posts, post


def test_it_deletes_post_when_requested_by_author() -> None:
    action, posts, post = make_setup()

    response = action.handle(
        make_request("DELETE", "/posts/delete", query=f"uuid={post.uuid}", headers=AUTHOR_AUTH)
    )

    assert response.status == 200
    assert json.loads(response.body()) == {"success": True, "data": {}}
    with pytest.raises(PostNotFoundException):
        posts.get(post.uuid)


def test_it_returns_403_when_requested_by_another_user() -> None:
    action, posts, post = make_setup()

    response = action.handle(
        make_request("DELETE", "/posts/delete", query=f"uuid={post.uuid}", headers=OTHER_AUTH)
    )

    assert response.status == 403
    assert posts.get(post.uuid) == post


def test_it_returns_401_without_or_with_invalid_token() -> None:
    action, _, post = make_setup()

    no_token = action.handle(make_request("DELETE", "/posts/delete", query=f"uuid={post.uuid}"))
    bad_token = action.handle(
        make_request(
            "DELETE",
            "/posts/delete",
            query=f"uuid={post.uuid}",
            headers={"Authorization": "Bearer unknown"},
        )
    )

    assert no_token.status == 401
    assert bad_token.status == 401


def test_it_returns_404_when_post_not_found() -> None:
    action, _, _ = make_setup()
    missing_uuid = UUID.random()

    response = action.handle(
        make_request("DELETE", "/posts/delete", query=f"uuid={missing_uuid}", headers=AUTHOR_AUTH)
    )

    assert response.status == 404


def test_it_returns_400_when_uuid_missing_or_invalid() -> None:
    action, _, _ = make_setup()

    missing = action.handle(make_request("DELETE", "/posts/delete", headers=AUTHOR_AUTH))
    invalid = action.handle(
        make_request("DELETE", "/posts/delete", query="uuid=not-a-uuid", headers=AUTHOR_AUTH)
    )

    assert missing.status == 400
    assert invalid.status == 400
