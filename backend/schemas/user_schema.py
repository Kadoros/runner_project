from pydantic import BaseModel, constr
from typing import Optional
from datetime import date
from enum import Enum

class UserRole(str, Enum):
    coach = "coach"
    student = "student"

class Gender(str, Enum):
    male = "male"
    female = "female"

FirstNameStr = constr(max_length=50)
SurNameStr = constr(max_length=50)

class UserBase(BaseModel):
    user_id: str
    password: constr(min_length=5, max_length=255)
    first_name: FirstNameStr
    sur_name: SurNameStr
    role: Optional[UserRole] = UserRole.student
    gender: Optional[Gender] = None
    date_of_birth: Optional[date] = None


class StudentRead(BaseModel):
    user_id: str
    first_name: str
    sur_name: str
    role: Optional[str] = None
    gender: Optional[str] = None
    date_of_birth: Optional[date] = None
    phone_number: Optional[str] = None
    score: Optional[int] = 0
    
    class Config:
        orm_mode = True