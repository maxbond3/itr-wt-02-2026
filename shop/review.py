from shop.product import Product
from shop.user import User


class Review:
    """Отзыв пользователя о конкретном товаре с оценкой"""

    def __init__(self, author: User, product: Product, rating: int, text: str) -> None:
        self._author = author
        self._product = product
        self._rating = rating
        self._text = text

    @property
    def rating(self) -> int:
        return self._rating

    @rating.setter
    def rating(self, value: int) -> None:
        if not (1 <= value <= 5):
            raise ValueError("Rating must be between 1 and 5")
        self._rating = value

    def is_positive(self) -> bool:
        return self._rating >= 4
