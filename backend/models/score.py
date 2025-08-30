from sqlalchemy import Column, Integer, String, ForeignKey
from database import Base 

class Score(Base):
    __tablename__ = "Scores"

    id = Column(Integer, primary_key=True)
    student_id = Column(String(45), ForeignKey("Users.user_id"), primary_key=True)
    score = Column(Integer)
