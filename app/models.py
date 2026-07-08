from sqlalchemy import Column, Integer, String
from app.database import Base

class Counter(Base):
    __tablename__ = "counters" # исправлено: должно быть __tablename__
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    value = Column(Integer, default=0) # считает количество посещений страницы