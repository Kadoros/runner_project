from pydantic import BaseModel

class ScoreBase(BaseModel):
    id: int
    student_id: str
    score: int