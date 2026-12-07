from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from shop.review import Review


class Product(ABC):
    """Базовый товар в каталоге интернет-магазина"""

    def __init__(self, title: str, price: float) -> None:
        self._title = title
        self._price = price
        self._reviews: list[Review] = []

    @property
    def title(self) -> str:
        return self._title

    @property
    def price(self) -> float:
        return self._price

    @price.setter
    def price(self, value: float) -> None:
        if value <= 0:
            raise ValueError("Price must be greater than zero")
        self._price = value

    @property
    def reviews(self) -> list[Review]:
        return self._reviews

    def add_review(self, review: Review) -> None:
        self._reviews.append(review)

    def remove_review(self, review: Review) -> bool:
        if review in self._reviews:
            self._reviews.remove(review)
            return True
        return False

    @abstractmethod
    def shipping_cost(self) -> float:
        pass


class DigitalProduct(Product):
    """Цифровой товар: в отличие от базового и физического товара доставляется мгновенно по ссылке и не требует оплаты доставки"""

    def __init__(self, title: str, price: float, download_url: str) -> None:
        super().__init__(title, price)
        self._download_url = download_url

    def shipping_cost(self) -> float:
        return 0.0


class PhysicalProduct(Product):
    """Физический товар: в отличие от цифрового имеет вес и требует расчёта стоимости доставки"""

    def __init__(self, title: str, price: float, weight_kg: float) -> None:
        super().__init__(title, price)
        if weight_kg <= 0:
            raise ValueError("Weight must be greater than zero")
        self._weight_kg = weight_kg

    def shipping_cost(self) -> float:
        return round(150.0 + self._weight_kg * 50.0, 2)
