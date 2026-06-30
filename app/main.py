from fastapi import FastAPI, HTTPException
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import redis
import os
import json

app = FastAPI()

DATABASE_URL = f"postgresql://{os.getenv('POSTGRES_USER', 'postgres')}:{os.getenv('POSTGRES_PASSWORD', 'password')}@{os.getenv('POSTGRES_HOST', 'db')}:{os.getenv('POSTGRES_PORT', '5432')}/{os.getenv('POSTGRES_DB', 'counter_db')}"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class Counter(Base):
    __tablename__ = "counters"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    value = Column(Integer, default=0)

Base.metadata.create_all(bind=engine)

redis_client = redis.Redis(host=os.getenv('REDIS_HOST', 'redis'), port=6379, decode_responses=True)

@app.get("/")
def read_root():
    return {"message": "Counter App is running"}

@app.get("/visit/{name}")
def visit_page(name: str):
    cache_key = f"visit:{name}"
    cached_value = redis_client.get(cache_key)
    
    if cached_value:
        return {"name": name, "visits": int(cached_value)}
    
    db = SessionLocal()
    counter = db.query(Counter).filter(Counter.name == name).first()
    
    if not counter:
        counter = Counter(name=name, value=1)
        db.add(counter)
    else:
        counter.value += 1
    
    db.commit()
    db.refresh(counter)
    db.close()
    
    redis_client.setex(cache_key, 60, counter.value)
    
    return {"name": name, "visits": counter.value}

@app.get("/stats")
def get_stats():
    db = SessionLocal()
    counters = db.query(Counter).all()
    result = {c.name: c.value for c in counters}
    db.close()
    return result