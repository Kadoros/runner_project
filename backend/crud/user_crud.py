from crud.score_crud import get_current_score_id
from models.user import User
from schemas.user_schema import UserBase
from sqlalchemy.orm import Session
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def create_user(user: UserBase, db: Session):
    hashed_password = pwd_context.hash(user.password)
    db_user = User(
        user_id=user.user_id,
        password=hashed_password,
        first_name=user.first_name,
        sur_name=user.sur_name,
        role=user.role,
        date_of_birth=user.date_of_birth,
        gender=user.gender)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def get_user_by_user_id(user_id: str, db: Session):
    return db.query(User).filter(User.user_id == user_id).first()

def check_login(user_id: str, password: str, db: Session):
    user = get_user_by_user_id(user_id=user_id, db=db)
    if not user:
        return None
    if not pwd_context.verify(password, user.password):
        return None
    return user

def get_students(db: Session):
    from crud.score_crud import get_score_by_student_id
    
    students = db.query(User).filter(User.role == "student").all()
    
    # 각 학생에게 score 정보 추가
    students_with_scores = []
    for student in students:
        student_dict = {
            "user_id": student.user_id,
            "first_name": student.first_name,
            "sur_name": student.sur_name,
            "role": student.role,
            "phone_number": student.phone_number,
            "date_of_birth": student.date_of_birth,
            "gender": student.gender
        }
        
        # score 정보 추가
        score_info = get_score_by_student_id(student.user_id, db)
        student_dict["score"] = score_info.score if hasattr(score_info, 'score') else 0
        
        students_with_scores.append(student_dict)
    
    return students_with_scores

def update_user(user_id: str, data: dict, db: Session):
    user = get_user_by_user_id(user_id=user_id, db=db)
    if not user:
        raise ValueError("User not found")
    
    # score 필드가 있는 경우 따로 처리
    score_value = data.pop("score", None)
    
    # 나머지 필드들은 user 테이블 업데이트
    for field in data:
        if hasattr(user, field):
            setattr(user, field, data[field])
    
    db.commit()
    db.refresh(user)
    
    print(f"Updated user {user_id} with data: {score_value}")
    # score 필드가 있는 경우 scores 테이블 처리
    if score_value is not None:
        from crud.score_crud import get_score_by_student_id, get_current_score_id
        from models.score import Score
        
        # 기존 score 정보 조회
        existing_score_info = get_score_by_student_id(user_id, db)
        
        if existing_score_info.score > 0:
            # 기존 레코드가 있으면 업데이트
            existing_score_info.score = score_value
            print(f"Updated existing score for user {user_id} with score {score_value}")
        else:
            # 기존 레코드가 없으면 새로 생성
            new_score = Score(
                id=get_current_score_id(),
                student_id=user_id,
                score=score_value
            )
            db.add(new_score)
            print(f"Created new score for user {user_id} with score {score_value}")
        
        db.commit()
    
    return user

def find_user_by_dob_with_name(first_name: str, sur_name: str, date_of_birth: str, db: Session):
    print(f"first_name: {first_name}, sur_name: {sur_name}, date_of_birth: {date_of_birth}")
    return db.query(User).filter(
        User.first_name == first_name,
        User.sur_name == sur_name,
        User.date_of_birth == date_of_birth
    ).first()

def change_password(user_id: str, new_password: str, db: Session):
    user = get_user_by_user_id(user_id=user_id, db=db)
    if not user:
        raise ValueError("User not found")
    
    user.password = pwd_context.hash(new_password)
    db.commit()
    db.refresh(user)
    return user