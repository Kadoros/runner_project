from datetime import date
from pydantic import BaseModel

class DeadlineBase(BaseModel):
    id: int
    deadline: date