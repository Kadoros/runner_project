from sqlalchemy import Column, Integer, String, ForeignKey, Enum
from sqlalchemy.orm import relationship
from database import Base  # 기존 Base 가져오기

event_types = (
    '100m', '200m', '400m', '800m', '1600m', '3200m', '100x4 Rely', '400x4 Rely'
)


class Record(Base):
    __tablename__ = "Records"

    record_id = Column(Integer, primary_key=True, autoincrement=True)
    student_id = Column(String(45), ForeignKey("Users.user_id"), nullable=False)
    event_id = Column(String(45), ForeignKey("Events.event_id"), nullable=False)
    event_type = Column(Enum(*event_types), nullable=False, default='100m')
    time = Column(Integer)  # 초 단위 저장 가정

    # 관계 정의
    student = relationship("User", back_populates="records")
    event = relationship("Event", back_populates="records")
