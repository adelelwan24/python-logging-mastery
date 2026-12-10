"""Lesson 01 example: the five levels and the root logger's default.

Run:  python lessons/01_why_logging/example.py
"""
import logging

root = logging.getLogger()          # no name means the root logger

print("--- 1. Before anything is logged ---")
print("root logger:", root)
print("root level :", logging.getLevelName(root.level))
print("handlers   :", root.handlers, "(none yet)")

print("\n--- 2. Calling every level with NO configuration ---")
logging.debug("debug: you will NOT see this")
logging.info("info: you will NOT see this either")
logging.warning("warning: visible (default threshold is WARNING)")
logging.error("error: visible")
logging.critical("critical: visible")

print("\n--- 3. The module-level helpers configured logging for us ---")
# logging.debug/info/warning/... call logging.basicConfig() when the root
# logger has no handlers, so the root now has a stderr StreamHandler.
print("handlers   :", root.handlers)

print("\n--- 4. Levels are just numbers ---")
for name in ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"):
    print(f"{name:<8} = {getattr(logging, name)}")

print("\n--- 5. Is a level enabled? ---")
print("INFO enabled?   ", root.isEnabledFor(logging.INFO))
print("WARNING enabled?", root.isEnabledFor(logging.WARNING))

print("\n--- 6. Lower the threshold and INFO appears ---")
root.setLevel(logging.INFO)
logging.info("info: NOW visible")
logging.debug("debug: still hidden (DEBUG=10 < INFO=20)")

print("\nTip: log output goes to stderr. Try:  python example.py 2>NUL")
