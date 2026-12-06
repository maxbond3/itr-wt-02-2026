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

    def delete_review(self, product: "Product", review: "Review") -> bool:
        return product.remove_review(review)


class Product:
    """Базовый товар в каталоге интернет-магазина"""

    def __init__(self, title: str, price: float) -> None:
        self._title = title
        self._price = price
        self._reviews: list["Review"] = []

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
    def reviews(self) -> list["Review"]:
        return self._reviews

    def add_review(self, review: "Review") -> None:
        self._reviews.append(review)

    def remove_review(self, review: "Review") -> bool:
        if review in self._reviews:
            self._reviews.remove(review)
            return True
        return False

    def shipping_cost(self) -> float:
        return 0.0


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


class FeedbackForm:
    """Форма обратной связи для отправки обращений в службу поддержки"""

    def __init__(self, sender_email: str, message: str) -> None:
        if "@" not in sender_email:
            raise ValueError("Sender email must contain '@' symbol")
        if not message.strip():
            raise ValueError("Message cannot be empty")
        self._sender_email = sender_email
        self._message = message
        self._is_sent = False

    def send(self) -> bool:
        self._is_sent = True
        return self._is_sent


if __name__ == "__main__":
    user = User("ivan", "ivan@mail.ru")
    admin = Admin("moderator", "moderator@mail.ru", access_level=2)

    ebook = DigitalProduct("Курс по Python", 2500.00, "https://practicum.yandex.ru/backend-developer/")
    laptop = PhysicalProduct("Ноутбук", 65000.00, weight_kg=2.3)

    catalog: list[Product] = [ebook, laptop]
    for item in catalog:
        print(f"Товар: {item.title}, доставка: {item.shipping_cost()} руб.")

    cart = Cart(user)
    cart.add(ebook)
    cart.add(laptop)
    print("Сумма товаров в корзине:", cart.total())
    print("Итого с доставкой:", cart.total_with_shipping())

    review = Review(user, laptop, 5, "Отличный ноутбук!")
    laptop.add_review(review)
    print("Отзыв положительный:", review.is_positive())
    print("Отзывов до модерации:", len(laptop.reviews))
    admin.delete_review(laptop, review)
    print("Отзывов после модерации:", len(laptop.reviews))

    form = FeedbackForm("ivan@mail.ru", "Подскажите сроки гарантии?")
    print("Форма отправлена:", form.send())
