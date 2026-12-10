"""Lesson 01 solution."""
import logging

SITUATIONS = {
    "Web server started on port 8000": logging.INFO,
    "Value of variable x inside the loop is 17": logging.DEBUG,
    "Config file missing, falling back to defaults": logging.WARNING,
    "Could not charge the customer's card": logging.ERROR,
    "Database is unreachable; the app cannot serve requests": logging.CRITICAL,
}


def visible_messages(threshold, messages):
    return [text for level, text in messages if level >= threshold]


if __name__ == "__main__":
    expected = [logging.INFO, logging.DEBUG, logging.WARNING, logging.ERROR, logging.CRITICAL]
    for (text, got), want in zip(SITUATIONS.items(), expected):
        assert got == want, f"{text!r}: expected {logging.getLevelName(want)}, got {got}"

    msgs = [(logging.DEBUG, "a"), (logging.INFO, "b"), (logging.WARNING, "c"), (logging.ERROR, "d")]
    assert visible_messages(logging.WARNING, msgs) == ["c", "d"]
    assert visible_messages(logging.DEBUG, msgs) == ["a", "b", "c", "d"]
    print("All checks passed! On to lesson 02.")
