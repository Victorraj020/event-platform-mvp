# ⚡ Python Event-Driven Backend Platform (MVP)

A lightweight, scalable, and event-driven backend system built in Python. This project demonstrates how to decouple services using an in-memory event bus, allowing for highly scalable and maintainable architectures without the complexity of external message brokers (like Kafka/RabbitMQ) for the initial version.

## 🚀 Features

*   **Async Event Bus**: Non-blocking, in-memory event dispatching using `asyncio`.
*   **Decoupled Services**: Microservices (Logger, Analytics, Notification) that react to events independently.
*   **API Gateway**: FastAPI-based gateway to ingest events and serve the UI.
*   **Real-time Dashboard**: A modern, dark-themed UI to visualize events live via WebSockets.
*   **Zero External Dependencies**: Runs entirely on a standard Python environment (no Redis/DB required).

## 🏗️ Architecture

1.  **Event Bus**: The core engine that routes events to subscribers. It ensures that publishers (like the API) are never blocked by slow subscribers.
2.  **API Gateway**: Exposes HTTP endpoints and WebSockets. It converts HTTP requests into internal Events.
3.  **Microservices**:
    *   `LoggerService`: Audits all activity.
    *   `AnalyticsService`: Aggregates stats on event types.
    *   `NotificationService`: Simulates sending emails for specific triggers (e.g., `user_signup`).

## 🛠️ Installation & Run

1.  **Clone the repository** (if applicable).
2.  **Install requirements**:
    ```bash
    pip install -r requirements.txt
    ```
3.  **Run the platform**:
    ```bash
    uvicorn gateway.main:app --reload
    ```
4.  **Open the Dashboard**:
    Visit [http://localhost:8000](http://localhost:8000) in your browser.

## 🧪 Usage

### 1. Via Dashboard
Use the built-in UI to publish events. Try:
*   **Event Name**: `user_signup`
*   **Payload**: `{"email": "alice@example.com", "tier": "gold"}`

You will see the event appear in the "Live Event Stream" immediately.

### 2. Via cURL (Terminal)
```bash
curl -X POST "http://localhost:8000/events/publish" \
     -H "Content-Type: application/json" \
     -d '{
           "event": "payment_processed",
           "data": { "amount": 99.99, "currency": "USD" }
         }'
```

## 🧩 How to Extend

To add a new service (e.g., `FraudDetectionService`):

1.  Create a file `services/fraud_detection/service.py`.
2.  Define your logic:
    ```python
    from shared.schemas import Event
    from event_bus.bus import EventBus

    async def check_fraud(event: Event):
        if event.data.get("amount", 0) > 10000:
            print("🚨 HIGH VALUE TRANSACTION DETECTED")

    def register(bus: EventBus):
        bus.subscribe("payment_processed", check_fraud)
    ```
3.  Import and register it in `gateway/main.py`:
    ```python
    from services.fraud_detection import service as fraud_service
    # ...
    fraud_service.register(bus)
    ```

## 🔮 Future Roadmap (Non-MVP Ideas)
*   **Persistence**: Add SQLite/Postgres to store events.
*   **Distributed Bus**: Replace in-memory bus with Redis or Kafka for multi-node scaling.
*   **Retries**: Implement Dead Letter Queues (DLQ) for failed subscribers.
