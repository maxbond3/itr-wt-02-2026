class BankAccount:
    """Банковский счёт с защитой от отрицательного баланса"""

    def __init__(self, owner: str, balance: float = 0) -> None:
        if balance < 0:
            raise ValueError("Balance cannot be negative")
        self._owner = owner
        self._balance = balance

    @property
    def balance(self) -> float:
        return self._balance

    @balance.setter
    def balance(self, value: float) -> None:
        if value < 0:
            raise ValueError("Balance cannot be negative")
        self._balance = value

    def deposit(self, amount: float) -> None:
        if amount <= 0:
            raise ValueError("Deposit amount must be positive")
        self._balance += amount

    def withdraw(self, amount: float) -> None:
        if amount <= 0:
            raise ValueError("Withdrawal amount must be positive")
        if amount > self._balance:
            raise ValueError("Withdrawal amount cannot be greater than balance")
        self._balance -= amount


class Shape:
    """Базовый класс геометрической фигуры"""

    PI = 3.14

    def area(self) -> float:
        raise NotImplementedError("Subclasses must implement area()")


class Circle(Shape):
    """Круг, вычисляющий площадь по радиусу"""

    def __init__(self, radius: float) -> None:
        if radius <= 0:
            raise ValueError("Radius must be positive")
        self._radius = radius

    def area(self) -> float:
        return Shape.PI * (self._radius ** 2)


class Rectangle(Shape):
    """Прямоугольник вычисляющий площадь по ширине и высоте"""

    def __init__(self, width: float, height: float) -> None:
        if width <= 0 or height <= 0:
            raise ValueError("Width and height must be positive")
        self._width = width
        self._height = height

    def area(self) -> float:
        return self._width * self._height


class Book:
    """Книга с название и автором"""

    def __init__(self, title: str, author: str) -> None:
        self._title = title
        self._author = author

    @property
    def title(self) -> str:
        return self._title

    @property
    def author(self) -> str:
        return self._author

    def __repr__(self) -> str:
        return f"Book(title={self._title}, author={self._author})"


class Library:
    """Библиотека, хранящая изолированную коллекцию книг"""

    def __init__(self) -> None:
        self._books: list[Book] = []

    def add_book(self, book: Book) -> None:
        if not isinstance(book, Book):
            raise TypeError("Only Book instance can be added to the library")
        self._books.append(book)

    def find_by_author(self, author: str) -> list[Book]:
        return [book for book in self._books if book.author == author]

    def count(self) -> int:
        return len(self._books)


if __name__ == "__main__":
    account = BankAccount("Анна", 100)
    print("Начальный баланс:", account.balance)
    account.deposit(50)
    print("После пополнение на 50:", account.balance)

    for shape in (Circle(7), Rectangle(5, 9)):
        print("Площадь фигуры:", shape.area())
    print("Circle(2).area():", Circle(2).area())
    print("Rectangle(3, 4).area():", Rectangle(3, 4).area())

    l1 = Library()
    l2 = Library()
    b1 = Book("Преступление и наказание", "Ф. М. Достоевский")
    b2 = Book("Идиот", "Ф. М. Достоевский")
    l1.add_book(b1)
    l2.add_book(b2)
    print("Книг в l1:", l1.count())
    print("Книг в l2:", l2.count())
    print("Поиск по автору:", l1.find_by_author("Ф. М. Достоевский"))
