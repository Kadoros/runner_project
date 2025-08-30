from pydantic import BaseModel
from typing import Optional
from enum import Enum

class EventType(str, Enum):
    m100 = "100m"
    m200 = "200m"
    m400 = "400m"
    m800 = "800m"
    m1600 = "1600m"
    m3200 = "3200m"
    relay_100x4 = "100x4 Rely"
    relay_400x4 = "400x4 Rely"

class RecordBase(BaseModel):
    student_id: str
    event_id: str
    time: int
    event_type: EventType

class RecordCreate(BaseModel):
    student_id: str
    event_id: str
    time: int
    event_type: Optional[EventType] = None

class RecordRead(RecordBase):
    record_id: int

    class Config:
        orm_mode = True