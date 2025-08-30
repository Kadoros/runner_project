from datetime import datetime
from models.score import Score
from schemas.score_schema import ScoreBase
from sqlalchemy.orm import Session

def create_score(db: Session, score: ScoreBase):
    db_score = Score(**score.dict())
    db.add(db_score)
    db.commit()
    db.refresh(db_score)
    return db_score

def get_current_score_id() -> int:
    """
    Returns the current year and semester as an integer.
    The semester is 0 for the first half of the year (January to June) and 1 for the second half (July to December).
    """
    current_year = datetime.now().year
    is_late_semester = datetime.now().month > 6
    return current_year * 10 + (1 if is_late_semester else 0)

def get_score_by_student_id(student_id: str, db: Session):
    # The ID is set to the current year * 10 + 1 if it's the second half of the year, or 0 if it's the first half.
    score_id = get_current_score_id()

    # If there is no score found with the given id and student_id, return a score of 0.
    db_score = db.query(Score).filter(Score.id == score_id, Score.student_id == student_id).first()
    if not db_score:
        return ScoreBase(id=score_id, student_id=student_id, score=0)
    
    return db_score