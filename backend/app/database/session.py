from app.config import settings
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

engine = create_engine(
    settings.database_url.render_as_string(hide_password=False),
    pool_pre_ping = True
)
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,)