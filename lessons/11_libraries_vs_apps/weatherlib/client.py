import logging

logger = logging.getLogger(__name__)   # "weatherlib.client"

_FAKE_DATA = {"cairo": 31, "oslo": -2}


def get_forecast(city):
    logger.debug("looking up forecast for %r", city)
    key = city.lower()
    if key not in _FAKE_DATA:
        logger.warning("no data for %r, returning None", city)
        return None
    logger.info("forecast for %s: %d C", city, _FAKE_DATA[key])
    return _FAKE_DATA[key]
