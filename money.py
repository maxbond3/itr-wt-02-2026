class Money:
    """Денежная сумма с указанием валюты и поддержкой сложения и сравнения"""

    def __init__(self, amount: float, currency: str = "RUB") -> None:
        self._amount = amount
        self._currency = currency

    @property
    def amount(self) -> float:
        return self._amount

    @property
    def currency(self) -> str:
        return self._currency

    def __str__(self) -> str:
        return f"{self._amount} {self._currency}"

    def __repr__(self) -> str:
        return f"Money(amount={self._amount}, currency={self._currency!r})"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Money):
            return NotImplemented
        return self._amount == other._amount and self._currency == other._currency

    def __add__(self, other: object) -> "Money":
        if not isinstance(other, Money):
            return NotImplemented
        if self._currency != other._currency:
            raise ValueError(
                f"Cannot add different currencies: {self._currency} and {other._currency}"
            )
        return Money(self._amount + other._amount, self._currency)


if __name__ == "__main__":
    m1 = Money(5)
    m2 = Money(7)
    m_usd = Money(5, "USD")

    print("str:", str(m1))
    print("repr:", repr(m1))

    print("Money(5) == Money(5):", m1 == Money(5))
    print("Money(5) == Money(7):", m1 == m2)
    print("Money(5) == Money(5, 'USD'):", m1 == m_usd)
    print("Money(5) == 5", m1 == 5)

    m_sum = m1 + m2
    print("Сумма:", repr(m_sum))
    print("Исходные не изменились:", repr(m1), repr(m2))

    try:
        _ = m1 + m_usd
    except ValueError as error:
        print("Ошибка сложения разных валют:", error)
