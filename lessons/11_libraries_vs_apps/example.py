"""Lesson 11 example: a library with NullHandler, the app taking control, captureWarnings,
logging uncaught exceptions, and listing existing loggers.

Run:  python lessons/11_libraries_vs_apps/example.py
"""
import logging
import sys
import warnings

import weatherlib   # our well-behaved library (it lives next to this file)

print("--- 1. Nothing configured: the library is silent ---")
print("weatherlib handlers:", logging.getLogger("weatherlib").handlers)
weatherlib.get_forecast("Atlantis")   # a WARNING, but the NullHandler keeps it quiet
print("(no output above: without the NullHandler, lastResort would have printed the warning)")


def main():
    print("\n--- 2. The application configures logging once ---")
    logging.basicConfig(level=logging.INFO, stream=sys.stdout,
                        format="%(levelname)-7s %(name)s: %(message)s")
    weatherlib.get_forecast("Cairo")
    weatherlib.get_forecast("Atlantis")

    print("\n--- 3. Tune the library by name ---")
    logging.getLogger("weatherlib").setLevel(logging.DEBUG)
    weatherlib.get_forecast("Oslo")
    logging.getLogger("weatherlib").setLevel(logging.ERROR)
    weatherlib.get_forecast("Atlantis")
    print("(silenced: weatherlib now only shows ERROR)")

    print("\n--- 4. captureWarnings: route warnings.warn into logging ---")
    logging.captureWarnings(True)
    warnings.warn("old_api() is deprecated", DeprecationWarning, stacklevel=1)

    print("\n--- 5. Which loggers exist? ---")
    for name in sorted(logging.root.manager.loggerDict):
        print("  ", name)


def log_uncaught(exc_type, exc, tb):
    if issubclass(exc_type, KeyboardInterrupt):
        sys.__excepthook__(exc_type, exc, tb)
        return
    logging.getLogger("app").critical("uncaught exception", exc_info=(exc_type, exc, tb))


if __name__ == "__main__":
    main()
    print("\n--- 6. sys.excepthook: uncaught exceptions get logged ---")
    sys.excepthook = log_uncaught
    # Simulate what would happen with a real crash (we call the hook directly so
    # this script still exits with code 0).
    try:
        {}["missing"]
    except KeyError:
        sys.excepthook(*sys.exc_info())
