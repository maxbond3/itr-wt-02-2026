# itr-wt-02-2026
Информационно-технологические решения на базе web-технологий

---


### ДЗ к уроку 5. Команды CLI и тестирование

**Задача 1. Тесты для `InMemoryUsersRepository`**
* Написаны тесты в `tests/repositories/users/test_in_memory_users_repository.py` (поиск по `uuid`, по `username` и проверка `UserNotFoundException`).
* `match` без экранирования, так как в сообщении `User not found: ...` нет спецсимволов регулярных выражений (только буквы, пробелы, двоеточие и дефисы UUID).
* Проверка падений (логи в `error_logs/`):
  * `test_it_saves_and_finds_user_by_uuid`: `UserNotFoundException: User not found: c7f3b948-0f41-481a-b40e-f8178ae967d9`
  * `test_it_finds_user_by_username`: `AssertionError: assert None == User(...)`
  * `test_it_throws_an_exception_when_user_not_found_by_username`: `Failed: DID NOT RAISE UserNotFoundException`
* Покрытие `in_memory.py` — 100%.

**Задача 2. `Arguments.get(name, default=None)`**
* Сначала написаны тесты на `default` и `from_argv(["n=0", "e="])`, красный запуск до реализации: `TypeError: Arguments.get() got an unexpected keyword argument 'default'`
* После реализации `default` через маркер `_UNSET` все тесты проходят.

**Задача 3. Покрытие `blog/commands` — 100%**
* Добавлен двойник `ExistingUserSpyRepository` и тест `test_it_does_not_save_anything_when_user_already_exists` (при дубликате список `saved` остаётся пустым).
* Добавлен тест запуска `cli.py` через `subprocess` (код возврата 1 без аргумента).
* Покрытие `blog/commands` — 100%.
* Пример строки, которую 100% покрытие не защитит от ошибки: `Name(arguments.get("first_name"), arguments.get("last_name"))` в `create_user_command.py`. Если перепутать аргументы местами, строка всё равно выполнится (покрытие останется 100%), а при одинаковых имени и фамилии в тесте (`"Ivan"`, `"Ivan"`) подмена останется незамеченной.

**Проверки:** `pytest`, `uvx ruff check .` и `uvx ruff format --check .` пройдены без замечаний.
