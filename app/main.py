from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.orm import Session
import redis
import os
from app.database import get_db
from app.models import Counter

app = FastAPI()

# Подключение к Redis
redis_client = redis.Redis(host=os.getenv('REDIS_HOST', 'redis'), port=6379, decode_responses=True)

@app.get("/")
def read_root():
    return {"message": "Counter App is running"}

# Эндпоинт для проверки здоровья (нужен для симуляции отказа)
@app.get("/health")
def health_check():
    return {"status": "healthy"}

@app.get("/visit/{name}")
# и кэширует статику через Redis
def visit_page(name: str, db: Session = Depends(get_db)):
    cache_key = f"visit:{name}"
    cached_value = redis_client.get(cache_key)
    
    if cached_value:
        return {"name": name, "visits": int(cached_value), "source": "cache"}
    
    counter = db.query(Counter).filter(Counter.name == name).first()
    
    if not counter:
        counter = Counter(name=name, value=1)
        db.add(counter)
    else:
        counter.value += 1
    
    db.commit()
    db.refresh(counter)
    
    # Кэшируем результат в Redis на 60 секунд
    redis_client.setex(cache_key, 60, counter.value)
    
    return {"name": name, "visits": counter.value, "source": "database"}

@app.get("/stats")
def get_stats(db: Session = Depends(get_db)):
    counters = db.query(Counter).all()
    result = {c.name: c.value for c in counters}
    return result