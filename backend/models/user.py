from sqlalchemy import Column, Integer, String, Enum, Date
from sqlalchemy.orm import relationship
from database import Base  # SQLAlchemy Base
import enum

class UserRole(enum.Enum):
    coach = "coach"
    student = "student"

class Gender(enum.Enum):
    male = "male"
    female = "female"

class User(Base):
    __tablename__ = "Users"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String(45), unique=True, nullable=False)
    first_name = Column(String(50), nullable=False)
    sur_name = Column(String(50), nullable=False)
    password = Column(String(255), nullable=False)
    role = Column(Enum(UserRole), default=UserRole.student)
    gender = Column(Enum(Gender), nullable=True)
    date_of_birth = Column(Date, nullable=True)
    phone_number = Column(String(20), nullable=True)

    records = relationship("Record", back_populates="student")