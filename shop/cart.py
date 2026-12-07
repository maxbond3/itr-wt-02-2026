from shop.product import Product
from shop.user import User


class Cart:
    """Корзина покупателя, хранящая выбранные товары"""

    def __init__(self, owner: User) -> None:
        self._owner = owner
        self._items: list[Product] = []

    def add(self, product: Product) -> None:
        self._items.append(product)

    def total(self) -> float:
        return sum(item.price for item in self._items)

    def total_with_shipping(self) -> float:
        return sum(item.price + item.shipping_cost() for item in self._items)

    def __len__(self) -> int:
        return len(self._items)

    def __str__(self) -> str:
        titles = ", ".join(item.title for item in self._items) or "пусто"
        return f"Корзина ({self._owner.username}): {len(self)} шт. [{titles}] на сумму {self.total()} руб."
