from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse
from pydantic import BaseModel
from typing import Dict, Any, List
import asyncio
import json
import sys
import os

# Fix path to allow running directly
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from event_bus.bus import EventBus
from shared.schemas import Event
from services.logger import service as logger_service
from services.analytics import service as analytics_service
from services.notification import service as notification_service

app = FastAPI(title="Event-Driven Backend Platform")

# 1. Initialize Event Bus
bus = EventBus()

# 2. Register Services
logger_service.register(bus)
analytics_service.register(bus)
notification_service.register(bus)

# 3. Connection Manager for WebSockets
from collections import deque

class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []
        # Keep the last 50 events in memory to show to new users
        self.event_history: deque = deque(maxlen=50)

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        
        # Replay history for the new connection
        for msg in self.event_history:
            await websocket.send_text(msg)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: str):
        # Store in history
        self.event_history.append(message)
        
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except:
                pass

manager = ConnectionManager()

# 4. Proxy/Wrapper to capture all events for the UI
# We subscribe the WebSocket broadcaster to the bus as a special service
async def ws_broadcast_listener(event: Event):
    # Convert to JSON and send
    msg = event.model_dump_json() # Pydantic v2
    await manager.broadcast(msg)

bus.subscribe("*", ws_broadcast_listener)


# 5. API Models
class PublishRequest(BaseModel):
    event: str
    data: Dict[str, Any]

# 6. Endpoints
@app.post("/events/publish")
async def publish_event(req: PublishRequest):
    """
    Ingest an event and dispatch it asynchronously.
    Returns immediately.
    """
    event = Event(name=req.event, data=req.data)
    
    # Fire and forget (the bus implementation handles non-blocking dispatch)
    await bus.publish(event)
    
    return {"status": "published", "event_id": str(event.timestamp)}

@app.get("/events/subscribers")
async def get_subscribers():
    """
    List all active subscribers (debug endpoint).
    """
    # Exposing internal state for demo purposes
    subs = {k: [f.__name__ for f in v] for k, v in bus._subscribers.items()}
    return {"subscribers": subs}

@app.get("/health")
async def health_check():
    return {"status": "ok", "services_loaded": True}

@app.get("/")
async def get():
    return FileResponse('gateway/static/index.html')

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            # We just keep the connection open to listen for broadcasts
            # Use receive_text just to handle client disconnects cleanly
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)

# Serve static files
app.mount("/static", StaticFiles(directory="gateway/static"), name="static")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
