"""Lesson 12 solution."""
import logging
import os

import pytest

BREAK_IT = os.getenv("BREAK_IT") == "1"   # the self-check sets this

logger = logging.getLogger("accounts")
_users = {}


def register_user(email, password):
    if "@" not in email:
        if BREAK_IT:
            logger.error("invalid email %s", email)
        raise ValueError("invalid email")
    if email in _users:
        logger.warning("duplicate registration for %s", "?" if BREAK_IT else email)
        raise KeyError(email)
    user_id = len(_users) + 1
    _users[email] = user_id
    logger.debug("hashing password %s", password if BREAK_IT else "<redacted>")
    logger.info("user registered", extra={"user_id": 999 if BREAK_IT else user_id})
    return user_id


@pytest.fixture(autouse=True)
def clean_users():
    _users.clear()


def test_success_logs_one_info(caplog):
    caplog.set_level(logging.INFO, logger="accounts")
    user_id = register_user("ada@example.com", "s3cret!")
    infos = [r for r in caplog.records if r.levelno == logging.INFO]
    assert [r.getMessage() for r in infos] == ["user registered"]
    assert infos[0].user_id == user_id


def test_password_never_logged(caplog):
    caplog.set_level(logging.DEBUG, logger="accounts")
    register_user("bob@example.com", "s3cret!")
    assert "s3cret!" not in caplog.text


def test_duplicate_warns_with_email(caplog):
    caplog.set_level(logging.INFO, logger="accounts")
    register_user("cy@example.com", "pw")
    caplog.clear()
    with pytest.raises(KeyError):
        register_user("cy@example.com", "pw")
    warnings = [r for r in caplog.records if r.levelno == logging.WARNING]
    assert len(warnings) == 1
    assert "cy@example.com" in warnings[0].getMessage()


def test_invalid_email_is_quiet(caplog):
    caplog.set_level(logging.DEBUG, logger="accounts")
    with pytest.raises(ValueError):
        register_user("not-an-email", "pw")
    assert not [r for r in caplog.records if r.levelno >= logging.WARNING]


if __name__ == "__main__":
    import subprocess
    import sys

    def run(break_it):
        env = dict(os.environ, BREAK_IT="1" if break_it else "0")
        cmd = [sys.executable, "-m", "pytest", __file__, "-q", "-p", "no:cacheprovider"]
        return subprocess.run(cmd, env=env, capture_output=True, text=True)

    good = run(break_it=False)
    print(good.stdout.strip().splitlines()[-1])
    assert good.returncode == 0, "your tests should PASS against the correct code\n" + good.stdout

    bad = run(break_it=True)
    summary = bad.stdout.strip().splitlines()[-1]
    print("against broken code:", summary)
    assert "4 failed" in summary, "each test must FAIL against the broken code (too weak?)"
    print("All checks passed! On to lesson 13.")
