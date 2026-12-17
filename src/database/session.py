import logging

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.core.config import settings

logger = logging.getLogger(__name__)


engine = create_engine(settings.DATABASE_URL,pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine,autoflush=False,autocommit=False)

#yield db provides that session to the API or service

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()