"""Lesson 03 example: named loggers, the hierarchy, effective levels, propagation.

Run:  python lessons/03_named_loggers/example.py
"""
import logging
import sys

logging.basicConfig(level=logging.WARNING, stream=sys.stdout,
                    format="%(levelname)-7s %(name)-22s %(message)s")

print("--- 1. Same name, same object ---")
a = logging.getLogger("shop.payments")
b = logging.getLogger("shop.payments")
print("a is b:", a is b)
print("this module's logger name:", logging.getLogger(__name__).name)

print("\n--- 2. The tree ---")
stripe = logging.getLogger("shop.payments.stripe")
print("parent of stripe before 'shop' exists:", stripe.parent.name)
shop = logging.getLogger("shop")   # creating 'shop' re-links the tree
lg = stripe
while lg is not None:
    print(f"  {lg.name!r:24} level={logging.getLevelName(lg.level)}")
    lg = lg.parent

print("\n--- 3. Effective level is inherited ---")
print("stripe effective level:", logging.getLevelName(stripe.getEffectiveLevel()), "(from root)")
logging.getLogger("shop").setLevel(logging.DEBUG)
print("after shop.setLevel(DEBUG):", logging.getLevelName(stripe.getEffectiveLevel()))
stripe.debug("visible: DEBUG is on for the whole 'shop' subtree")
logging.getLogger("other.module").debug("hidden: 'other' still inherits WARNING from root")

print("\n--- 4. Parent LOGGER levels are not re-checked during propagation ---")
logging.getLogger("shop").setLevel(logging.ERROR)
stripe.setLevel(logging.DEBUG)
stripe.debug("visible! stripe allowed DEBUG; 'shop' at ERROR does not block propagation")
stripe.setLevel(logging.NOTSET)  # back to inheriting

print("\n--- 5. The duplicate-line bug ---")
handler = logging.StreamHandler(sys.stdout)
handler.setFormatter(logging.Formatter("DUPLICATE >> %(name)s %(message)s"))
shop.addHandler(handler)
stripe.error("printed twice: once by shop's handler, once by root's")

print("\n--- 6. Fix: propagate = False (or better: only configure the root) ---")
shop.propagate = False
stripe.error("printed once: the record stops at 'shop'")
