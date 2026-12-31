from collections.abc import Iterator
from fastapi import Depends
from sqlalchemy import create_engine, text
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session, sessionmaker
from typing import Annotated
from .config import settings

engine = create_engine(settings.database_url, echo=settings.db_echo)
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)

def get_db() -> Iterator[Session]:
    with SessionLocal() as session:
        yield session

SessionDep = Annotated[Session, Depends(get_db)]

def database_status() -> str:
    check = text("SELECT 1")
    try:
        with Session(engine) as session:
            session.execute(check)
            return "ok"
    except OperationalError as e:
        print(e)
        return "down"
    except Exception as e:
        print(e)
        return "unknown error"
    
    