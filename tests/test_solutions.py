"""Smoke tests for the whole course.

- every example*.py and solution.py runs and exits with code 0
- every UNSOLVED exercise.py fails (so a student can't "pass" by doing nothing)
- the pytest suites inside lesson 12 and the capstone pass

Run:  pytest tests/ -v
"""
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
LESSONS = ROOT / "lessons"
ENV = {**os.environ, "PYTHONIOENCODING": "utf-8", "LOG_FORMAT": "", "LOG_LEVEL": ""}
ENV = {k: v for k, v in ENV.items() if v != ""}


def run(args, cwd=ROOT, timeout=120):
    return subprocess.run([sys.executable, *args], cwd=cwd, env=ENV, capture_output=True,
                          text=True, encoding="utf-8", errors="replace", timeout=timeout)


def scripts(pattern):
    found = sorted(LESSONS.glob(f"*/{pattern}"))
    return pytest.mark.parametrize("script", found, ids=[f"{p.parent.name}/{p.name}" for p in found])


@scripts("example*.py")
def test_example_runs(script):
    result = run([str(script)])
    assert result.returncode == 0, result.stdout[-2000:] + result.stderr[-2000:]


@scripts("solution.py")
def test_solution_passes(script):
    result = run([str(script)])
    assert result.returncode == 0, result.stdout[-2000:] + result.stderr[-2000:]
    assert "All checks passed" in result.stdout


@scripts("exercise.py")
def test_unsolved_exercise_fails(script):
    result = run([str(script)])
    assert result.returncode != 0, f"{script} passes without being solved"


def test_capstone_test_suite():
    capstone = LESSONS / "16_production_capstone" / "capstone"
    result = run(["-m", "pytest", "tests", "-q", "-p", "no:cacheprovider"], cwd=capstone)
    assert result.returncode == 0, result.stdout[-3000:]


def test_capstone_cli_runs():
    capstone = LESSONS / "16_production_capstone" / "capstone"
    for fmt in ("text", "json"):
        result = run(["-m", "order_service", "--format", fmt], cwd=capstone)
        assert result.returncode == 0, result.stdout[-2000:] + result.stderr[-2000:]
        assert "batch finished" in result.stdout
