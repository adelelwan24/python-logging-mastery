"""Lesson 01 exercise: choose the right level.

Replace each `None` below with the correct logging level constant
(logging.DEBUG, logging.INFO, logging.WARNING, logging.ERROR or logging.CRITICAL).
Then complete the function at the bottom.

Run:  python lessons/01_why_logging/exercise.py
"""
import logging

# Which level fits each situation?
SITUATIONS = {
    "Web server started on port 8000": None,                       # TODO
    "Value of variable x inside the loop is 17": None,             # TODO
    "Config file missing, falling back to defaults": None,         # TODO
    "Could not charge the customer's card": None,                  # TODO
    "Database is unreachable; the app cannot serve requests": None,  # TODO
}


def visible_messages(threshold, messages):
    """Return the messages a logger with this threshold would emit.

    `messages` is a list of (level, text) pairs.
    TODO: keep only the pairs whose level is >= threshold, and return
    their texts in the same order.
    """
    return []  # TODO


# ---------------------------------------------------------------- self-check
if __name__ == "__main__":
    expected = [logging.INFO, logging.DEBUG, logging.WARNING, logging.ERROR, logging.CRITICAL]
    for (text, got), want in zip(SITUATIONS.items(), expected):
        assert got == want, f"{text!r}: expected {logging.getLevelName(want)}, got {got}"

    msgs = [(logging.DEBUG, "a"), (logging.INFO, "b"), (logging.WARNING, "c"), (logging.ERROR, "d")]
    assert visible_messages(logging.WARNING, msgs) == ["c", "d"], "default root threshold is WARNING"
    assert visible_messages(logging.DEBUG, msgs) == ["a", "b", "c", "d"]
    print("All checks passed! On to lesson 02.")
