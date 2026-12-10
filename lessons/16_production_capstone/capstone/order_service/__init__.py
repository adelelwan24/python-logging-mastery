"""order_service: the capstone application for the Python Logging Mastery course."""
import logging

# Good manners even for an app package: if someone imports it as a library,
# it stays quiet until THEY configure logging (lesson 11).
logging.getLogger(__name__).addHandler(logging.NullHandler())
