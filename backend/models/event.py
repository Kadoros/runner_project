from sqlalchemy import Column, String, Date
from database import Base  # SQLAlchemy Base
from sqlalchemy.orm import relationship

class Event(Base):
    __tablename__ = "Events"

    event_id = Column(String(45), primary_key=True, index=True, nullable=False)
    date = Column(Date, nullable=True)
    event_category = Column(String(100), nullable=True)


    # 관계 정의
    records = relationship("Record", back_populates="event")