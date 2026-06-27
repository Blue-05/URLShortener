from sqlalchemy import Integer,String,Column
from database import Base

class URLs(Base):
    __tablename__ = "urls"

    id = Column(Integer,primary_key=True,index=True)
    code = Column(String,index=True)
    url = Column(String)
    clicks = Column(Integer,default=0)

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String)