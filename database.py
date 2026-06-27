from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase

DB_URL = "sqlite:///./shortener.db"

eng = create_engine(DB_URL,connect_args={"check_same_thread":False})

LocalSession = sessionmaker(autoflush=False,bind=eng)

class Base(DeclarativeBase):
    pass