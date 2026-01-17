import logging
from typing import Dict
from shared.schemas import Event
from event_bus.bus import EventBus

logger = logging.getLogger("analytics_service")
logger.setLevel(logging.INFO)
if not logger.handlers:
    handler = logging.StreamHandler()
    formatter = logging.Formatter('%(asctime)s - [ANALYTICS_SERVICE] - %(message)s')
    handler.setFormatter(formatter)
    logger.addHandler(handler)

class AnalyticsService:
    def __init__(self):
        self.stats: Dict[str, int] = {}
        self.total_events = 0

    async def handle_event(self, event: Event):
        """
        Count event occurrences.
        """
        self.stats[event.name] = self.stats.get(event.name, 0) + 1
        self.total_events += 1

        # Log summary every 5 events to avoid noise, or if it's a specific 'dump_stats' event
        if self.total_events % 5 == 0:
            self.log_summary()

    def log_summary(self):
        logger.info(f"--- ANALYTICS SUMMARY ---")
        for name, count in self.stats.items():
            logger.info(f"Event '{name}': {count}")
        logger.info(f"-------------------------")

service_instance = AnalyticsService()

def register(bus: EventBus):
    bus.subscribe("*", service_instance.handle_event)
    logger.info("Service Registered")
