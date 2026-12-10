"""Lesson 12 example: runs the example test file with pytest.

Read test_example.py: that is the real example. This script just runs it.

Run:  python lessons/12_testing_logs/example.py
 (or: pytest lessons/12_testing_logs/test_example.py -v)
"""
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).parent

if __name__ == "__main__":
    sys.exit(pytest.main([str(HERE / "test_example.py"), "-v", "-p", "no:cacheprovider",
                          "--rootdir", str(HERE)]))
