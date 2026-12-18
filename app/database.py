from sqlalchemy import (create_engine)
from sqlalchemy.orm import sessionmaker, Session

from app.config import settings

#compose.yaml -> "POSTGRES_USER:PASTGRES_PASSWORD@localhost:5432/POSTGRES_DB"

engine = create_engine(settings.database_url, pool_pre_ping=True, connect_args={"connect_timeout": 5})

SessionLocal = sessionmaker(bind=engine, autoflush=True)

async def get_db():
    db: Session = SessionLocal()
    try:
        yield db
    finally:
        db.close()