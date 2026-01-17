from datetime import datetime
from typing import Any, Dict
from pydantic import BaseModel, Field
import time

class Event(BaseModel):
    """
    Standard envelope for all events in the system.
    """
    name: str = Field(..., description="The unique name of the event (e.g., 'user_created')")
    data: Dict[str, Any] = Field(default_factory=dict, description="The payload of the event")
    timestamp: float = Field(default_factory=time.time, description="Unix timestamp of when the event was published")

    class Config:
        json_schema_extra = {
            "example": {
                "name": "image_uploaded",
                "data": {
                    "user_id": "123",
                    "file_size": 2048
                },
                "timestamp": 1678900000.0
            }
        }
