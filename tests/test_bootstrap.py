import io
import logging
from pathlib import Path
from wsgiref.util import setup_testing_defaults

import pytest

import bootstrap
from http_server import application, log_requests


@pytest.fixture(autouse=True)
def cleanup_blog_logger() -> None:
    yield
    logger = logging.getLogger("blog")
    for handler in logger.handlers:
        handler.close()
    logger.handlers.clear()


@pytest.mark.parametrize(
    ("raw_value", "expected"),
    [
        ("1", True),
        ("true", True),
        ("YES", True),
        ("0", False),
        ("", False),
        ("off", False),
    ],
)
def test_it_parses_env_flag_values(
    monkeypatch: pytest.MonkeyPatch, raw_value: str, expected: bool
) -> None:
    monkeypatch.setenv("TEST_FLAG", raw_value)

    assert bootstrap.env_flag("TEST_FLAG") is expected


def test_it_returns_false_when_env_flag_is_absent(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("TEST_FLAG", raising=False)

    assert bootstrap.env_flag("TEST_FLAG") is False


def test_it_uses_null_handler_when_no_logging_flags_enabled(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("LOG_TO_FILES", raising=False)
    monkeypatch.delenv("LOG_TO_CONSOLE", raising=False)
    monkeypatch.delenv("LOG_LEVEL", raising=False)

    logger = bootstrap.build_logger()

    assert len(logger.handlers) == 1
    assert isinstance(logger.handlers[0], logging.NullHandler)


def test_it_writes_info_and_error_to_separate_files(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setattr(bootstrap, "BASE_DIR", tmp_path)
    monkeypatch.setenv("LOG_TO_FILES", "1")
    monkeypatch.delenv("LOG_TO_CONSOLE", raising=False)
    monkeypatch.delenv("LOG_LEVEL", raising=False)

    logger = bootstrap.build_logger()
    logger.info("info message")
    logger.error("error message")

    for handler in logger.handlers:
        handler.close()

    main_log = (tmp_path / "logs" / "blog.log").read_text(encoding="utf-8")
    error_log = (tmp_path / "logs" / "blog.error.log").read_text(encoding="utf-8")

    assert "info message" in main_log
    assert "error message" not in main_log
    assert "error message" in error_log
    assert "info message" not in error_log


def test_it_rotates_log_files_when_max_bytes_exceeded(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setattr(bootstrap, "BASE_DIR", tmp_path)
    monkeypatch.setattr(bootstrap, "LOG_MAX_BYTES", 200)
    monkeypatch.setattr(bootstrap, "LOG_BACKUP_COUNT", 2)
    monkeypatch.setenv("LOG_TO_FILES", "1")

    logger = bootstrap.build_logger()
    for i in range(20):
        logger.info("rotation test message number %s", i)

    for handler in logger.handlers:
        handler.close()

    logs_dir = tmp_path / "logs"
    assert (logs_dir / "blog.log").exists()
    assert (logs_dir / "blog.log.1").exists()
    assert (logs_dir / "blog.log.2").exists()


def test_it_respects_log_level_env_variable(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setattr(bootstrap, "BASE_DIR", tmp_path)
    monkeypatch.setenv("LOG_TO_FILES", "1")
    monkeypatch.setenv("LOG_LEVEL", "warning")

    logger = bootstrap.build_logger()
    logger.info("hidden info")
    logger.warning("visible warning")

    for handler in logger.handlers:
        handler.close()

    main_log = (tmp_path / "logs" / "blog.log").read_text(encoding="utf-8")
    assert "hidden info" not in main_log
    assert "visible warning" in main_log


def test_it_throws_value_error_on_invalid_log_level(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LOG_LEVEL", "loud")

    with pytest.raises(ValueError, match="LOG_LEVEL"):
        bootstrap.build_logger()


def test_it_closes_previous_handlers_on_rebuild(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setattr(bootstrap, "BASE_DIR", tmp_path)
    monkeypatch.setenv("LOG_TO_FILES", "1")

    first_logger = bootstrap.build_logger()
    first_handlers = list(first_logger.handlers)

    second_logger = bootstrap.build_logger()

    assert all(isinstance(h, logging.FileHandler) and h.stream is None for h in first_handlers)
    for handler in second_logger.handlers:
        handler.close()


def test_it_logs_http_request_method_path_and_status(caplog: pytest.LogCaptureFixture) -> None:
    test_logger = logging.getLogger("http_test")
    test_logger.setLevel(logging.INFO)
    wrapped = log_requests(application, test_logger)

    environ_404 = {"REQUEST_METHOD": "GET", "PATH_INFO": "/nope"}
    setup_testing_defaults(environ_404)

    bad_body = b"{broken json"
    environ_400 = {
        "REQUEST_METHOD": "POST",
        "PATH_INFO": "/users/create",
        "CONTENT_LENGTH": str(len(bad_body)),
        "wsgi.input": io.BytesIO(bad_body),
    }
    setup_testing_defaults(environ_400)

    with caplog.at_level(logging.INFO, logger="http_test"):
        list(wrapped(environ_404, lambda status, headers, exc_info=None: None))
        list(wrapped(environ_400, lambda status, headers, exc_info=None: None))

    assert "GET /nope 404" in caplog.text
    assert "POST /users/create 400" in caplog.text
