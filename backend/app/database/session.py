from collections.abc import Generator
from contextlib import contextmanager

from sqlalchemy.orm import Session

from app.database.connection import SessionLocal


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


@contextmanager
def get_session():
    session = SessionLocal()

    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


class DatabaseSession:

    @staticmethod
    def create() -> Session:
        return SessionLocal()

    @staticmethod
    def close(session: Session) -> None:
        if session:
            session.close()

    @staticmethod
    def rollback(session: Session) -> None:
        if session:
            session.rollback()

    @staticmethod
    def commit(session: Session) -> None:
        if session:
            session.commit()