import logging
import asyncio
from shared.schemas import Event
from event_bus.bus import EventBus

logger = logging.getLogger("notification_service")
logger.setLevel(logging.INFO)
if not logger.handlers:
    handler = logging.StreamHandler()
    formatter = logging.Formatter('%(asctime)s - [NOTIFICATION_SERVICE] - %(message)s')
    handler.setFormatter(formatter)
    logger.addHandler(handler)

async def handle_user_signup(event: Event):
    email = event.data.get("email", "unknown")
    logger.info(f"Sending welcome email to {email}...")
    await asyncio.sleep(0.5) # Simulate IO delay
    logger.info(f"Welcome email SENT to {email}")

async def handle_payment(event: Event):
    amount = event.data.get("amount", 0)
    logger.info(f"Sending receipt for ${amount}...")
    await asyncio.sleep(0.5)
    logger.info(f"Receipt SENT for ${amount}")

def register(bus: EventBus):
    bus.subscribe("user_signup", handle_user_signup)
    bus.subscribe("payment_processed", handle_payment)
    logger.info("Service Registered")
