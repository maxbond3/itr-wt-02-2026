import inspect
from typing import Any, get_type_hints

from blog.exceptions import NotFoundException


class DIContainer:
    def __init__(self) -> None:
        self._resolves: dict[type, Any] = {}
        self._singletons: set[type] = set()
        self._resolving: list[type] = []

    def bind(self, type_: type, resolver: type | object) -> None:
        self._resolves[type_] = resolver
        self._singletons.discard(type_)

    def singleton(self, type_: type, cls: type) -> None:
        """Привязывает тип к единственному экземпляру, создаваемому из указанного класса"""
        self._resolves[type_] = cls
        self._singletons.add(type_)

    def get[T](self, type_: type[T]) -> T:
        if type_ in self._resolving:
            cycle = " -> ".join(t.__qualname__ for t in [*self._resolving, type_])
            raise NotFoundException(f"Circular dependency: {cycle}")

        if type_ in self._resolves:
            resolver = self._resolves[type_]
            if isinstance(resolver, type):
                instance = self.get(resolver)
                if type_ in self._singletons:
                    self._resolves[type_] = instance
                    self._singletons.discard(type_)
                return instance
            return resolver

        if not self._can_create(type_):
            raise NotFoundException(f"Cannot resolve type: {self._type_name(type_)}")

        constructor = type_.__init__
        if constructor is object.__init__:
            return type_()

        self._resolving.append(type_)
        try:
            hints = get_type_hints(constructor)
            arguments: dict[str, Any] = {}

            for name, parameter in inspect.signature(constructor).parameters.items():
                if name == "self" or parameter.kind in (
                    parameter.VAR_POSITIONAL,
                    parameter.VAR_KEYWORD,
                ):
                    continue

                if name not in hints:
                    raise NotFoundException(
                        f"Cannot resolve parameter without type hint: {type_.__qualname__}.{name}"
                    )

                try:
                    arguments[name] = self.get(hints[name])
                except NotFoundException as error:
                    if parameter.default is parameter.empty or str(error).startswith(
                        "Circular dependency:"
                    ):
                        raise

            return type_(**arguments)
        finally:
            self._resolving.pop()

    def has(self, type_: type) -> bool:
        try:
            self.get(type_)
        except NotFoundException:
            return False
        return True

    @staticmethod
    def _can_create(type_: object) -> bool:
        if (
            not isinstance(type_, type)
            or type_.__module__ == "builtins"
            or inspect.isabstract(type_)
        ):
            return False

        constructor = type_.__init__
        return constructor is object.__init__ or inspect.isfunction(constructor)

    @staticmethod
    def _type_name(type_: object) -> str:
        if isinstance(type_, type):
            return f"{type_.__module__}.{type_.__qualname__}"
        return repr(type_)
