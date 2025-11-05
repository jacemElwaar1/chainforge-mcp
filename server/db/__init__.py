from .base import Base, engine, SessionLocal  # noqa: F401
from . import models  # noqa: F401


def init_db():
    Base.metadata.create_all(bind=engine)
