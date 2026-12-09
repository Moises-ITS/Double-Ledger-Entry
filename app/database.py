from sqlalchemy import (
    text,
    create_engine,
    select,
    ForeignKey,
    Named,
    TypedColumns,
    Table,
    Column,
    Integer,
    String,
    MetaData,
    insert,
)
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.exc import OperationalError

from app.config import settings
from app.models import User, Post, Comment

#compose.yaml -> "POSTGRES_USER:PASTGRES_PASSWORD@localhost:5432/POSTGRES_DB"
DATABASE_URL = (
    "postgresql+psycopg://"
    "social:devpassword@localhost:5434/socialdb"
)

engine = create_engine(DATABASE_URL,
                       pool_pre_ping=True,
                       connect_args={"connect_timeout": 5}
)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=True,
)

def check_database_connection() -> bool:
    try:
        with engine.connect() as conn:
            return conn.execute(text("SELECT 1")).scalar_one() == 1
    except OperationalError:
        return False

def get_db():
    db: Session = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_user_details(user_id):
    with Session() as session:
        # stmt = select(User).where(User.id==user_id)
        stmt = session.get(User, user_id)
        # res = session.execute(stmt).scalars().one()
        print(stmt)

async def create_user_db(name, username, email, password):
    with Session() as session:
        res = session.execute(insert(User).values(name=name, username=username, email=email, password=password))
        session.commit()
'''
POST
- Create User
- Create Post
- Create Comment
GET
- Get User
- GET POST
- Get Comment
DELETE
- DELETE User
- DELETE POST
- DELETE Comment
'''