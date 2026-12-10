# Lesson 03: Named loggers, the hierarchy and propagation

## Stop using the root logger in your modules

```python
# at the top of every module
import logging
logger = logging.getLogger(__name__)

def charge(order_id):
    logger.info("charging order %s", order_id)
```

`__name__` is the module's dotted path (`shop.payments.stripe`), so every log record says
where it came from, and the logger tree mirrors your package tree for free.

`getLogger(name)` always returns **the same object** for the same name. Calling it in
many places is cheap and safe.

## The hierarchy

Dots in logger names create parent/child relationships:

```
root  ("")
 └── shop
      ├── shop.payments
      │     └── shop.payments.stripe
      └── shop.inventory
```

A parent logger does not need to exist "first": `getLogger("a.b.c")` works on its own, and
the tree is fixed up as more loggers are created.

## Effective level

A new logger has level `NOTSET` (0), which means "ask my parent". Python walks up the tree
until it finds a logger with a level set. That is the **effective level**.

```python
logging.getLogger("shop").setLevel(logging.DEBUG)
logging.getLogger("shop.payments.stripe").getEffectiveLevel()   # DEBUG, inherited from "shop"
```

This lets you turn on DEBUG for **one subsystem** while the rest of the app stays at WARNING.

## Propagation

After a logger handles a record with its own handlers, it **passes the record up** to the
handlers of its ancestors (if `logger.propagate` is True, the default).

```
shop.payments.stripe.info("hi")
   → handlers on shop.payments.stripe   (if any)
   → handlers on shop.payments          (if any)
   → handlers on shop                   (if any)
   → handlers on root                   ← usually the only ones
```

Two important details:

1. **The level check happens once**, at the logger you called, using its *effective level*.
   While a record propagates, parent **logger** levels are *not* checked again; only the
   **handler** levels are.
2. If a logger and one of its ancestors both have handlers, the message is printed **twice**.
   That is the classic "duplicate log lines" bug. Fix it by attaching handlers only at the
   root (best), or by setting `propagate = False` on the child.

## Pitfalls
- Using `logging.info()` (root) inside modules: you lose the module name and per-module control.
- `getLogger(__file__)`: file paths are not dotted names. Use `__name__`.
- When you run a script directly, its `__name__` is `"__main__"`. That's fine.
- Duplicate lines: see point 2 above.

## What you should now know
- [ ] Why every module should use `logging.getLogger(__name__)`
- [ ] How dotted names form a tree, and how the effective level is found
- [ ] How propagation works, and why it can cause duplicate lines

**Next:** [Lesson 04: Messages and exceptions](../04_format_strings/README.md)
