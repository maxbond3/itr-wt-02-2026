from blog.auth_token import AuthToken
from blog.exceptions import AuthTokenRepositoryException, PostNotFoundException
from blog.post import Post
from blog.repositories.auth_tokens.interface import AuthTokensRepository
from blog.repositories.posts.interface import PostsRepository
from blog.uuid import UUID


class InMemoryAuthTokensRepository(AuthTokensRepository):
    def __init__(self) -> None:
        self.tokens: dict[str, AuthToken] = {}

    def save(self, auth_token: AuthToken) -> None:
        self.tokens[auth_token.token] = auth_token

    def get(self, token: str) -> AuthToken:
        if token not in self.tokens:
            raise AuthTokenRepositoryException(f"Cannot find token: {token}")
        return self.tokens[token]

    def delete(self, token: str) -> None:
        if token not in self.tokens:
            raise AuthTokenRepositoryException(f"Cannot find token: {token}")
        del self.tokens[token]


class InMemoryPostsRepository(PostsRepository):
    def __init__(self) -> None:
        self.posts: dict[UUID, Post] = {}

    def save(self, post: Post) -> None:
        self.posts[post.uuid] = post

    def get(self, uuid: UUID) -> Post:
        if uuid not in self.posts:
            raise PostNotFoundException(f"Post not found: {uuid}")
        return self.posts[uuid]

    def delete(self, uuid: UUID) -> None:
        if uuid not in self.posts:
            raise PostNotFoundException(f"Post not found: {uuid}")
        del self.posts[uuid]
