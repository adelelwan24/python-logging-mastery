"""The code under test for lesson 12."""
import logging
import re

logger = logging.getLogger("shop.payments")


class GatewayError(Exception):
    pass


def charge(order_id, amount, gateway):
    """Try the gateway up to 3 times. Logs a WARNING per retry and an ERROR on final failure."""
    for attempt in range(1, 4):
        try:
            gateway(amount)
        except GatewayError:
            logger.warning("retrying order %s (attempt %d)", order_id, attempt,
                           extra={"order_id": order_id})
        else:
            logger.info("charged order %s", order_id, extra={"order_id": order_id})
            return True
    logger.error("giving up on order %s", order_id, extra={"order_id": order_id})
    return False


class RedactFilter(logging.Filter):
    PATTERN = re.compile(r"(token|password)=\S+")

    def filter(self, record):
        msg = record.getMessage()
        redacted = self.PATTERN.sub(r"\1=***", msg)
        if redacted != msg:
            record.msg, record.args = redacted, ()
        return True
