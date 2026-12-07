from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from shop.product import Product
    from shop.review import Review


class User:
    """Пользователь интернет-магазина"""

    def __init__(self, username: str, email: str) -> None:
        self._username = username
        self._email = email

    @property
    def username(self) -> str:
        return self._username

    @property
    def email(self) -> str:
        return self._email

    @email.setter
    def email(self, value: str) -> None:
        if "@" not in value:
            raise ValueError("Email must contain '@' symbol")
        self._email = value

    def can_moderate(self) -> bool:
        return False


class Admin(User):
    """Админстратор магазина: в отличие от обычного пользователя имеет права модерации и может удалять отзывы"""

    def __init__(self, username: str, email: str, access_level: int = 1) -> None:
        super().__init__(username, email)
        self._access_level = access_level

    def can_moderate(self) -> bool:
        return True

    def delete_review(self, product: Product, review: Review) -> bool:
        return product.remove_review(review)
