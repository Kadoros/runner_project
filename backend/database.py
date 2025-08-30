from databases import Database
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine

DATABASE_URL = "mysql+aiomysql://root:wcjeong@localhost:3306/web"

database = Database(DATABASE_URL)

engine = create_engine(DATABASE_URL.replace("aiomysql", "pymysql"))
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()