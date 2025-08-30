from datetime import date, timedelta
from fastapi import FastAPI, HTTPException, Request, Depends, Header, Body
from fastapi.middleware.cors import CORSMiddleware
from typing import Tuple

from sqlalchemy.orm import Session
from database import SessionLocal, engine, database, Base
from crud import deadline_crud, user_crud, event_crud, record_crud
from schemas.user_schema import StudentRead, UserBase
from schemas.event_schema import EventBase
from schemas.record_schema import RecordBase, RecordCreate, RecordRead
from auth.security import create_access_token, get_current_user
from ranking import should_update_ranking, update_ranking, is_ranking_exists, get_content_type_winners, get_top_rankings, get_user_rank, get_rankings_by_content_type, get_awards, set_coach_award

app = FastAPI()

# 토큰 연장 처리
# def sliding_session(
#     authorization: str = Header(..., alias="Authorization"),
#     renew_threshold: int = 60  # 만료까지 60초 이하 남으면 갱신
# ) -> tuple[str, str | None]:
#     try:
#         scheme, token = authorization.split()
#         if scheme.lower() != "bearer":
#             raise ValueError
#     except Exception:
#         raise HTTPException(status_code=401, detail="Invalid authorization header")
#     payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
#     user_id: str = payload.get("sub")
#     exp = payload.get("exp")
#     if user_id is None or exp is None:
#         raise HTTPException(status_code=401, detail="Invalid token")
#     now = datetime.now(timezone.utc).timestamp()
#     # 만료까지 renew_threshold(초) 이하 남았으면 새 토큰 발급
#     new_token = None
#     if exp - now < renew_threshold:
#         new_token = create_access_token(user_id=user_id)
#     return user_id, new_token

# @app.get("/student/me")
# async def read_me(
#     session=Depends(sliding_session),
#     db: Session = Depends(get_db)
# ):
#     user_id, new_token = session
#     user = user_crud.get_user_by_user_id(user_id, db=db)
#     if not user:
#         raise HTTPException(status_code=404, detail="User not found")
#     response = {"user": user}
#     if new_token:
#         response["access_token"] = new_token
#         response["token_type"] = "bearer"
#     return response

# DB 연결
@app.on_event("startup")
async def startup():
    # 데이터베이스 연결
    await database.connect()
    # 테이블 생성
    Base.metadata.create_all(bind=engine)

@app.on_event("shutdown")
async def shutdown():
    # 데이터베이스 연결 해제
    await database.disconnect()

# DB 세션 주입
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# 유저 생성
@app.post("/signup/", response_model=UserBase)
async def create_user(user: UserBase, db: Session = Depends(get_db)):
    print(user)
    db_user = user_crud.get_user_by_user_id(user_id=user.user_id, db=db)
    if db_user:
        raise HTTPException(status_code=400, detail="User Id already registered")
    """
    Create a new user in the database.
    """
    return user_crud.create_user(db=db, user=user)  

# Vue dev server가 실행되는 주소를 origin으로 등록
origins = [
    "http://localhost:5173",  # Vite 개발 서버 주소
    # 필요하면 여기에 추가 가능
    # "http://127.0.0.1:5173",
    # "https://your-frontend-domain.com"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # 또는 ["*"]로 전체 허용(개발용)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def read_root():
    return "This is root path from MyAPI"

@app.post("/login")
async def login(request: Request, db: Session = Depends(get_db)):
    data = await request.json()

    user_id = data.get("user_id")
    password = data.get("password")

    user = user_crud.get_user_by_user_id(db=db, user_id=user_id)
    if not user or not user_crud.pwd_context.verify(password, user.password):
        raise HTTPException(status_code=400, detail="Invalid user_id or password")
    
    # 랭킹 업데이트 로직
    ranking_updated = False
    try:
        # 랭킹이 존재하지 않거나 데드라인이 지났으면 업데이트
        if should_update_ranking(db):
            update_ranking(db)
            ranking_updated = True
    except Exception as e:
        print(f"Ranking update error: {e}")
        # 랭킹 업데이트 실패해도 로그인은 성공
    
    access_tocken = create_access_token(user_id=user.user_id)
    
    response = {"access_token": access_tocken, "token_type": "bearer", "role": user.role}
    
    # 랭킹이 업데이트되었거나 존재할 때만 winners 정보 추가
    if ranking_updated:
        try:
            winners = get_content_type_winners(db)
            response["winners"] = winners
        except Exception as e:
            print(f"Winners fetch error: {e}")
            response["winners"] = {}

    return response

@app.get("/students", response_model=list[StudentRead])
async def get_students_api(db: Session = Depends(get_db)):
    students = user_crud.get_students(db)
    return students

# Delete user by user_id(post method)
@app.post("/delete_user/{user_id}")
async def delete_user(user_id: str, db: Session = Depends(get_db)):
    db_user = user_crud.get_user_by_user_id(user_id=user_id, db=db)
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    
    db.delete(db_user)
    db.commit()
    
    return {"message": f"User {user_id} deleted successfully"}

@app.get("/events", response_model=list[EventBase])
async def get_events(db: Session = Depends(get_db)):
    return event_crud.get_event(db)

@app.post("/delete_event/{event_id}")
async def delete_event(event_id: str, db: Session = Depends(get_db)):
    db_event = event_crud.get_user_by_event_id(event_id=event_id, db=db)
    if not db_event:
        raise HTTPException(status_code=404, detail="Event not found")
    
    db.delete(db_event)
    db.commit()
    
    return {"message": f"Event {event_id} deleted successfully"}

@app.post("/add_event", response_model=EventBase)
async def create_event(event: EventBase, db: Session = Depends(get_db)):
    db_event = event_crud.get_user_by_event_id(event_id=event.event_id, db=db)
    if db_event:
        raise HTTPException(status_code=400, detail="Event ID already registered")
    
    return event_crud.create_event(event=event, db=db)

@app.put("/update_event/{event_id}")
async def update_event(event_id: str, data: dict = Body(...), db: Session = Depends(get_db)):
    """이벤트 정보 업데이트"""
    db_event = event_crud.get_user_by_event_id(event_id=event_id, db=db)
    if not db_event:
        raise HTTPException(status_code=404, detail="Event not found")
    
    # 업데이트할 필드들 처리
    for field, value in data.items():
        if hasattr(db_event, field) and value is not None:
            setattr(db_event, field, value)
    
    db.commit()
    db.refresh(db_event)
    
    return {"message": f"Event {event_id} updated successfully", "event": db_event}

@app.post("/add_record", response_model=RecordRead)
async def add_record(data: dict, db: Session = Depends(get_db)):
    print(f"Received data: {data}")  # 디버깅용
    
    student_id = data.get("student_id")
    event_id = data.get("event_id")
    time = data.get("time")
    event_type = data.get("event_type")
    
    if not (student_id and event_id and time):
        raise HTTPException(status_code=400, detail="Missing fields")
    
    record = RecordCreate(
        student_id=student_id, 
        event_id=event_id, 
        time=time,
        event_type=event_type
    )
    return record_crud.create_record(record=record, db=db)

@app.put("/update_record/{record_id}")
async def update_record(record_id: int, data: dict = Body(...), db: Session = Depends(get_db)):
    """기록 정보 업데이트"""
    db_record = record_crud.get_user_by_record_id(record_id=record_id, db=db)
    if not db_record:
        raise HTTPException(status_code=404, detail="Record not found")
    
    # 업데이트할 필드들 처리
    if "student_id" in data and data["student_id"]:
        # student_id 유효성 검사
        from models.user import User
        db_student = db.query(User).filter(User.user_id == data["student_id"]).first()
        if not db_student:
            raise HTTPException(status_code=400, detail=f"Student with ID {data['student_id']} does not exist")
        db_record.student_id = data["student_id"]
    
    if "event_id" in data and data["event_id"]:
        # event_id 유효성 검사
        from models.event import Event
        db_event = db.query(Event).filter(Event.event_id == data["event_id"]).first()
        if not db_event:
            raise HTTPException(status_code=400, detail=f"Event with ID {data['event_id']} does not exist")
        db_record.event_id = data["event_id"]
    
    if "time" in data and data["time"] is not None:
        db_record.time = data["time"]
    
    if "event_type" in data and data["event_type"]:
        db_record.event_type = data["event_type"]
    
    db.commit()
    db.refresh(db_record)
    
    # 업데이트된 기록을 RecordRead 형태로 반환
    from models.user import User
    student = db.query(User).filter(User.user_id == db_record.student_id).first()
    student_name = f"{student.first_name} {student.sur_name}" if student else db_record.student_id
    
    return {
        "message": f"Record {record_id} updated successfully",
        "record": {
            "record_id": db_record.record_id,
            "student_id": student_name,
            "event_id": db_record.event_id,
            "time": db_record.time,
            "event_type": db_record.event_type
        }
    }

@app.get("/records", response_model=list[RecordRead])
async def get_records(db: Session = Depends(get_db)):
    return record_crud.get_records(db)

@app.post("/delete_record/{record_id}")
async def delete_record(record_id: int, db: Session = Depends(get_db)):
    db_record = record_crud.get_user_by_record_id(record_id=record_id, db=db)
    if not db_record:
        raise HTTPException(status_code=404, detail="Record not found")
    
    db.delete(db_record)
    db.commit()
    
    return {"message": f"Record {record_id} deleted successfully"}

from fastapi import Header, HTTPException, Depends
from auth.security import get_current_user

@app.get("/student/me")
async def read_me(authorization: str = Header(..., alias="Authorization"), db: Session = Depends(get_db)):
    try:
        scheme, token = authorization.split()
        if scheme.lower() != "bearer":
            raise ValueError
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid authorization header")
    user_id = get_current_user(token)
    user = user_crud.get_user_by_user_id(user_id, db=db)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return user_crud.get_user_by_user_id(user_id, db=db)

@app.post("/update_fields")
async def update_user_fields(
    data: dict = Body(...),
    db: Session = Depends(get_db)
):
    user_id = data.get("user_id")
    if not user_id:
        raise HTTPException(status_code=400, detail="user_id is required")
    user = user_crud.get_user_by_user_id(user_id=user_id, db=db)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    user = user_crud.update_user(user_id=user_id, data=data, db=db)
    return {"message": "User updated successfully", "user": user}

@app.post("/find")
async def find_user(
    body: dict = Body(...),
    db: Session = Depends(get_db)
):
    find_type = body.get("type")

    if not find_type:
        raise HTTPException(status_code=400, detail="Type is required")
    
    print(f"body: {body}")
    
    if find_type == "ID":
        user = user_crud.find_user_by_dob_with_name(
            first_name=body.get("first_name"),
            sur_name=body.get("sur_name"),
            date_of_birth=body.get("date_of_birth"),
            db=db
        )
        return {"user_id": user.user_id} if user else {"message": "User not found"}
    
    else:
        user = user_crud.find_user_by_dob_with_name(
            first_name=body.get("first_name"),
            sur_name=body.get("sur_name"),
            date_of_birth=body.get("date_of_birth"),
            db=db
        )

        print(f"find_user: {user}")
        if user.user_id != body.get("user_id"):
            raise HTTPException(status_code=404, detail="User not found")
        
        reset_token = create_access_token(user_id=user.user_id, expires_delta=timedelta(minutes=1))
        return {"message": "User found", "reset_token": reset_token}

# reset_password API
@app.post("/reset_password")
async def reset_password(data: dict = Body(...), db: Session = Depends(get_db)):
    reset_token = data.get("reset_token")
    new_password = data.get("new_password")
    if not reset_token or not new_password:
        raise HTTPException(status_code=400, detail="Token and new password required")
    try:
        user_id = get_current_user(reset_token)
    except:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    user = user_crud.get_user_by_user_id(user_id=user_id, db=db)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user = user_crud.change_password(user_id=user_id, new_password=new_password, db=db)
    return {"message": "Password reset successful"}

@app.put("/set_deadline")
async def create_or_update_deadline(data: dict = Body(...), db: Session = Depends(get_db)):
    """
    Create or update a deadline.
    """
    deadline = data.get("deadline")
    if not deadline:
        raise HTTPException(status_code=400, detail="Deadline is required")
    return deadline_crud.create_or_update_deadline(db=db, deadline=deadline)

@app.get("/get_deadline")
async def get_deadline_api(db: Session = Depends(get_db)):
    """
    Get the current deadline.
    """
    return deadline_crud.get_deadline(db)

# 랭킹 관련 API
@app.get("/rankings/top")
async def get_top_rankings_api(content_type: str, limit: int = 10, db: Session = Depends(get_db)):
    """상위 랭킹 조회"""
    try:
        # 랭킹이 없으면 업데이트
        if not is_ranking_exists(content_type):
            update_ranking(db)
        return get_top_rankings(content_type, limit, db)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get rankings: {str(e)}")

@app.get("/rankings/user/{user_id}")
async def get_user_ranking_api(user_id: str, content_type: str, db: Session = Depends(get_db)):
    """특정 사용자 랭킹 조회"""
    try:
        # 랭킹이 없으면 업데이트
        if not is_ranking_exists(content_type):
            update_ranking(db)
        return get_user_rank(user_id, content_type, db)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get user ranking: {str(e)}")

@app.get("/rankings/content_type/{content_type}")
async def get_content_type_rankings_api(content_type: str, limit: int = 10, db: Session = Depends(get_db)):
    """content_type별 랭킹 조회"""
    try:
        # 랭킹이 없으면 업데이트
        if not is_ranking_exists(content_type):
            update_ranking(db)
        return get_rankings_by_content_type(db, content_type, limit)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get content type rankings: {str(e)}")

@app.get("/rankings/winners")
async def get_winners_api(db: Session = Depends(get_db)):
    """각 content_type별 1등 조회"""
    try:
        return get_content_type_winners(db)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get winners: {str(e)}")

@app.post("/rankings/update")
async def force_update_rankings_api(db: Session = Depends(get_db)):
    """랭킹 강제 업데이트"""
    try:
        update_ranking(db)
        return {"message": "Rankings updated successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to update rankings: {str(e)}")

# Awards 관련 API
@app.get("/awards")
async def get_awards_api():
    """모든 어워드 정보 조회"""
    try:
        print(get_awards())
        return get_awards()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get awards: {str(e)}")

@app.post("/awards/coach")
async def set_coach_award_api(data: dict = Body(...), db: Session = Depends(get_db)):
    """코치 어워드 설정"""
    try:
        student_id = data.get("student_id")
        if not student_id:
            raise HTTPException(status_code=400, detail="student_id is required")
        
        set_coach_award(student_id, db)
        return {"message": "Coach award set successfully", "student_id": student_id}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to set coach award: {str(e)}")