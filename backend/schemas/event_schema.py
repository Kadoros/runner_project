from pydantic import BaseModel
from typing import Optional
from datetime import date

class EventBase(BaseModel):
    event_id: str
    date: Optional[date]
    event_category: Optional[str]