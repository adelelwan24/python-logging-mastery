# Python Logging Mastery

A hands-on course that takes you from `print()` debugging to production-grade logging systems.
You get 16 lessons in 4 stages. Each lesson builds on the one before.

## How to use this course

Each lesson lives in `lessons/NN_topic/` and contains:

| File          | What to do with it |
|---------------|--------------------|
| `README.md`   | Read this first. It explains the concept, the common pitfalls and what you should know by the end. |
| `example.py`  | Run it, read the output, then change it and run it again. |
| `exercise.py` | Fill in the `TODO`s. Run it: the self-check at the bottom tells you if you got it right. |
| `solution.py` | Look at it only after you have tried the exercise. |

```bash
# set up once
python -m venv .venv
.venv\Scripts\activate          # Windows   (source .venv/bin/activate on macOS/Linux)
pip install -r requirements.txt

# then, for each lesson, run from the repository root:
python lessons/01_why_logging/example.py
python lessons/01_why_logging/exercise.py
```

**Requires Python 3.12+** (a few lessons use 3.12 features such as `%(taskName)s` and QueueHandler in `dictConfig`).
Lessons 1 to 14 use only the standard library (plus optional PyYAML in lesson 09 and pytest in lesson 12).
Lessons 15 and 16 use `structlog`, `loguru` and `opentelemetry`.

> **Windows tip:** if you see `UnicodeEncodeError` in your console, run `set PYTHONIOENCODING=utf-8` first.

## Roadmap

### Stage 1: Foundations
- [ ] [01 Why logging?](lessons/01_why_logging/README.md): print vs logging, levels, the root logger
- [ ] [02 basicConfig](lessons/02_basicconfig/README.md): quick setup and its traps
- [ ] [03 Named loggers](lessons/03_named_loggers/README.md): `getLogger(__name__)`, the hierarchy, propagation
- [ ] [04 Messages and exceptions](lessons/04_format_strings/README.md): LogRecord, lazy formatting, tracebacks

### Stage 2: Core architecture
- [ ] [05 Handlers](lessons/05_handlers/README.md): where logs go
- [ ] [06 Formatters](lessons/06_formatters/README.md): what logs look like
- [ ] [07 Filters](lessons/07_filters/README.md): which logs pass, and adding data to them
- [ ] [08 Rotating and special handlers](lessons/08_rotating_and_more/README.md): the `logging.handlers` toolbox

### Stage 3: Configuration and real apps
- [ ] [09 dictConfig](lessons/09_dictconfig/README.md): configuration as data
- [ ] [10 Context](lessons/10_context/README.md): `extra`, LoggerAdapter, contextvars, request IDs
- [ ] [11 Libraries vs apps](lessons/11_libraries_vs_apps/README.md): NullHandler and good behaviour
- [ ] [12 Testing logs](lessons/12_testing_logs/README.md): `caplog`, `assertLogs`

### Stage 4: Mastery
- [ ] [13 Structured JSON logging](lessons/13_structured_json/README.md)
- [ ] [14 Concurrency](lessons/14_concurrency/README.md): threads, processes, asyncio, QueueHandler
- [ ] [15 Third-party tools](lessons/15_third_party/README.md): structlog and loguru
- [ ] [16 Production and capstone](lessons/16_production_capstone/README.md): performance, security, OpenTelemetry and a final project

## The one-picture summary

```
logger.info("msg")                                   (your code)
      │
      ▼
 ┌──────────┐ level check  ┌─────────┐  creates   ┌───────────┐
 │  Logger  │─────────────▶│ Filters │──────────▶ │ LogRecord │
 └──────────┘              └─────────┘            └─────┬─────┘
      │ propagate to parent loggers                     │
      ▼                                                 ▼
 ┌──────────┐ level check  ┌─────────┐          ┌─────────────┐
 │ Handler  │─────────────▶│ Filters │────────▶ │  Formatter  │──▶ console / file / network
 └──────────┘              └─────────┘          └─────────────┘
```

By lesson 8 you will be able to explain every box in this diagram.

## Check that everything works

```bash
pytest tests/
```

This runs every example and solution, checks that every *unsolved* exercise fails,
and runs the lesson 12 and capstone test suites.
