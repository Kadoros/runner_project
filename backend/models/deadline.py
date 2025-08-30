from sqlalchemy import Column, Integer, Date
from database import Base 

class Deadline(Base):
    __tablename__ = "Deadlines"

    id = Column(Integer, primary_key=True)
    deadline = Column(Date, nullable=False)
