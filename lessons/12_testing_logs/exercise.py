"""Lesson 12 exercise: write the tests.

The function `register_user` below has logging requirements. Write the four tests marked
TODO, using the `caplog` fixture. Each test must FAIL if the requirement is broken.

Requirements:
  1. A successful registration logs exactly one INFO record "user registered" with
     extra field `user_id` equal to the returned id.
  2. The password must NEVER appear in any log output, at any level (including DEBUG).
  3. A duplicate email logs a WARNING whose message contains the email.
  4. An invalid email logs NOTHING at WARNING or above (it is a user error, not a system problem).

Run:  python lessons/12_testing_logs/exercise.py
 (or: pytest lessons/12_testing_logs/exercise.py -v)

The self-check runs your tests twice: against the correct code (they must pass) and
against a deliberately broken version (all four must fail).
"""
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
    pass  # TODO


def test_password_never_logged(caplog):
    pass  # TODO  (hint: caplog.set_level(logging.DEBUG))


def test_duplicate_warns_with_email(caplog):
    pass  # TODO  (hint: pytest.raises(KeyError))


def test_invalid_email_is_quiet(caplog):
    pass  # TODO


# ---------------------------------------------------------------- self-check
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
