import asyncio
import logging
from typing import Callable, Coroutine, Dict, List, Any
from shared.schemas import Event

# Configure a simple logger for the bus itself
logger = logging.getLogger("event_bus")
logger.setLevel(logging.INFO)
if not logger.handlers:
    handler = logging.StreamHandler()
    formatter = logging.Formatter('%(asctime)s - [EVENT_BUS] - %(message)s')
    handler.setFormatter(formatter)
    logger.addHandler(handler)

SubscriberFunc = Callable[[Event], Coroutine[Any, Any, None]]

class EventBus:
    """
    Asynchronous, in-memory event bus.
    """
    def __init__(self):
        self._subscribers: Dict[str, List[SubscriberFunc]] = {}

    def subscribe(self, event_name: str, callback: SubscriberFunc):
        """
        Register a callback for a specific event. 
        Use '*' to subscribe to all events.
        """
        if event_name not in self._subscribers:
            self._subscribers[event_name] = []
        
        self._subscribers[event_name].append(callback)
        logger.info(f"Subscribed {callback.__name__} to '{event_name}'")

    async def publish(self, event: Event):
        """
        Dispatch an event to all interested subscribers asynchronously.
        Does NOT block the publisher.
        """
        listeners = self._subscribers.get(event.name, []) + self._subscribers.get("*", [])
        
        if not listeners:
            logger.debug(f"No listeners for event '{event.name}'")
            return

        # Create tasks for all listeners to run concurrently
        # We wrap them to handle exceptions individually so one failure doesn't stop others
        tasks = [self._safe_dispatch(listener, event) for listener in listeners]
        
        # Fire and forget - or we could gather if we wanted to wait (but req says "Never block")
        # Since we are already async, we can await asyncio.gather to ensure they run, 
        # but technically "Never block the publisher" might imply background tasks.
        # However, in asyncio, await gather(return_exceptions=True) is non-blocking to the *system* 
        # but waits for completion. 
        # To strictly "Return immediately" as requested in API Gateway, the gateway will just call 
        # `await bus.publish(event)` which effectively hands off to this.
        # If the subscribers are slow, we don't want to hold up the request?
        # The prompt says: "Never block the publisher".
        # If we use asyncio.create_task for each, they will run in background.
        
        for task in tasks:
            asyncio.create_task(task)

    async def _safe_dispatch(self, listener: SubscriberFunc, event: Event):
        try:
            await listener(event)
        except Exception as e:
            logger.error(f"Error in subscriber {listener.__name__} processing '{event.name}': {e}")
