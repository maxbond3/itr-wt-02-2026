from abc import ABC, abstractmethod


class PaymentMethod(ABC):
    """Абстрактный базовый класс способа оплаты"""

    def __init__(self, method_name: str) -> None:
        self._method_name = method_name

    def describe(self) -> None:
        print("Способ оплаты:", self._method_name)

    @abstractmethod
    def pay(self, amount: float) -> str:
        pass


class CardPayment(PaymentMethod):
    """Оплата банковской картой"""

    def __init__(self, card_last_digits: str) -> None:
        super().__init__("Банковская карта")
        self._card_last_digits = card_last_digits

    def pay(self, amount: float) -> str:
        if amount <= 0:
            raise ValueError("Payment amount must be positive")
        return f"Оплачено {amount} руб. картой *{self._card_last_digits}"


class CashPayment(PaymentMethod):
    """Оплата наличными при получении"""

    def __init__(self, currency: str) -> None:
        super().__init__("Наличные")
        self._currency = currency

    def pay(self, amount: float) -> str:
        if amount <= 0:
            raise ValueError("Payment amount must be positive")
        return f"Принято наличными: {amount} {self._currency}"


class BrokenPayment(PaymentMethod):
    """Неполная реализация без метода pay для проверки TypeError"""

    def __init__(self) -> None:
        super().__init__("Незавершённый способ")


if __name__ == "__main__":
    try:
        PaymentMethod("Тест")
    except TypeError as error:
        print("Ошибка создания PaymentMethod:", error)

    try:
        BrokenPayment()
    except TypeError as error:
        print("Ошибка создания BrokenPayment:", error)

    card = CardPayment("4276")
    cash = CashPayment("RUB")

    for payment_method in (card, cash):
        payment_method.describe()
        print(payment_method.pay(100))
