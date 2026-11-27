from collections.abc import Generator

from sqlalchemy.orm import Session

from app.database.session import SessionLocal


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()
#ین تابع به FastAPI اجازه می‌ده برای هر درخواست، یک Session بسازه و بعد از اتمام درخواست اون رو ببنده.