from models.records import Record
from schemas.record_schema import RecordBase, RecordRead
from sqlalchemy.orm import Session
from models.user import User 

def create_record(record: RecordBase, db: Session):
    # Records 테이블에 새로운 레코드를 생성하는 함수
    """
    Create a new record in the database.
    :param record: RecordBase instance containing the record data
    :param db: SQLAlchemy session
    :return: The created record instance
    """

    # Validate the input data
    if not record.student_id or not record.event_id:
        raise ValueError("Student ID and Event ID must be provided")
    if not record.time:
        raise ValueError("Time must be provided")
    
    # student_id와 event_id가 존재하는지 확인
    from models.user import User
    from models.event import Event
    db_student = db.query(User).filter(User.user_id == record.student_id).first()
    db_event = db.query(Event).filter(Event.event_id == record.event_id).first()
    if not db_student:
        raise ValueError(f"Student with ID {record.student_id} does not exist")
    if not db_event:
        raise ValueError(f"Event with ID {record.event_id} does not exist")
    
    # Create a new Record instance
    db_record = Record(
        student_id=record.student_id,
        event_id=record.event_id,
        time=record.time,
        event_type=record.event_type if record.event_type else '100m'  # 기본값 설정
    )
    """
    Create a new record in the database.
    :param record: RecordBase instance containing the record data
    :param db: SQLAlchemy session
    :return: The created record instance
    """

    db.add(db_record)
    db.commit()
    db.refresh(db_record)
    return RecordRead(
        record_id=db_record.record_id,
        student_id=f"{db_student.first_name} {db_student.sur_name}",
        event_id=db_record.event_id,
        time=db_record.time,
        event_type=db_record.event_type
    )

def get_user_by_user_id(user_id: str, db: Session):
    return db.query(Record).filter(Record.student_id == user_id).first()

def get_user_by_record_id(record_id: str, db: Session):
    return db.query(Record).filter(Record.record_id == record_id).first()

def get_records(db: Session):
    # 얻어온 정보에서 student_id를 Users에서 검색해서 sur_name과 first_name을 추가하는 로직 추가
    records = db.query(Record).all()
    result = []
    for record in records:
        # 학생 정보를 가져와서 RecordBase에 추가
        student = db.query(User).filter(User.user_id == record.student_id).first()
        if student:
            record.student_id = f"{student.first_name} {student.sur_name}"
        record_data = {
            "record_id": record.record_id,
            "student_id": record.student_id,
            "event_id": record.event_id,
            "time": record.time,
            "event_type": record.event_type
        }
        result.append(record_data)
    return result