from shop import Admin, Cart, DigitalProduct, FeedbackForm, Product, Review, User
from shop import PhysicalProduct as PhysicalItem

if __name__ == "__main__":
    user = User("ivan", "ivan@mail.ru")
    admin = Admin("moderator", "moderator@mail.ru", access_level=2)

    ebook = DigitalProduct("Курс по Python", 2500.00, "https://practicum.yandex.ru/backend-developer/")
    laptop = PhysicalItem("Ноутбук", 65000.00, weight_kg=2.3)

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
