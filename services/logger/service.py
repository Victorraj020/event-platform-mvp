import logging
from shared.schemas import Event
from event_bus.bus import EventBus

logger = logging.getLogger("logger_service")
logger.setLevel(logging.INFO)
if not logger.handlers:
    handler = logging.StreamHandler()
    formatter = logging.Formatter('%(asctime)s - [LOGGER_SERVICE] - %(message)s')
    handler.setFormatter(formatter)
    logger.addHandler(handler)

async def handle_event(event: Event):
    """
    Callback that logs every event.
    """
    logger.info(f"RECEIVED: {event.name} | PAYLOAD: {event.data}")

def register(bus: EventBus):
    """
    Register this service's subscriptions.
    """
    bus.subscribe("*", handle_event)
    logger.info("Service Registered")
