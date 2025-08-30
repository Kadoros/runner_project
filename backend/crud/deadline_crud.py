from datetime import date, datetime
from models.deadline import Deadline

# deadline id is current date * 10 + 후반기 0 전반기 1 으로 구한다.
def generate_deadline_id() -> int:
    today = date.today()
    semester = 0 if today.month > 6 else 1
    return today.year * 10 + semester

def get_deadline(db):
    """
    Retrieve a deadline by its ID.
    """

    return db.query(Deadline).filter(Deadline.id == generate_deadline_id()).first()


def create_or_update_deadline(db, deadline):
    # 문자열인 경우 date 객체로 변환
    if isinstance(deadline, str):
        try:
            deadline = datetime.strptime(deadline, "%Y-%m-%d").date()
        except ValueError:
            raise ValueError("Invalid date format. Use YYYY-MM-DD format.")
    
    if not isinstance(deadline, date):
        raise ValueError("Deadline must be a date object or valid date string.")
    
    if deadline < date.today():
        raise ValueError("Deadline cannot be in the past.")

    # get_deadline 함수가 필요하므로,
    if get_deadline(db):
        db_deadline = get_deadline(db)
        db_deadline.deadline = deadline
    else:
        db_deadline = Deadline(id=generate_deadline_id(), deadline=deadline)
        db.add(db_deadline)
    db.commit()
    db.refresh(db_deadline)
    return db_deadline