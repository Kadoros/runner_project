from models.event import Event
from schemas.event_schema import EventBase
from sqlalchemy.orm import Session


def create_event(event: Event, db: Session):
    db_event = Event(
        event_id=event.event_id,
        date=event.date,
        event_category=event.event_category)
    db.add(db_event)
    db.commit()
    db.refresh(db_event)
    return db_event

def get_user_by_event_id(event_id: str, db: Session):
    return db.query(Event).filter(Event.event_id == event_id).first()

def get_event(db: Session):
    return db.query(Event).all()